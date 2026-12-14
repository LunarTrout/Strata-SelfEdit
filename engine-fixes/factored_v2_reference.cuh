// Integration reference for projection_diagnostic.cu, NOT compiled in this audit.
// Host MUST preallocate buffers for max_rank; keep all pointers stable across CUDA graphs.
// Replace the existing factored_kernel, not the legacy projector. One 128-thread block per row.
#pragma once
#include <cuda_runtime.h>
#include <cuda_fp16.h>
#include <stdint.h>
#include <math.h>

namespace selfedit_v2 {
constexpr int kThreads = 128;
constexpr int kMaxRank = 64;
constexpr double kNormEps = 1e-12;
// Preserve numeric meaning in the current kernel/artifact convention.
enum GateMode : int { ALWAYS = 0, RELU_COS = 1, STEP = 2 };
struct Meta { int rank; int mode; int preserve_norm; };
__device__ inline float read_x(float x) { return x; }
__device__ inline float read_x(uint16_t x) { return __half2float(__ushort_as_half(x)); }

// A full-block reduction; every call must be reached by every thread.
__device__ inline double sum_block(double value, double* tmp) {
    // Barrier BEFORE overwriting protects readers of the previous result.
    __syncthreads();
    tmp[threadIdx.x] = value;
    __syncthreads();
    for (int step = kThreads/2; step; step/=2) {
        if (threadIdx.x < step) tmp[threadIdx.x] += tmp[threadIdx.x + step];
        __syncthreads();
    }
    const double result = tmp[0];
    __syncthreads();
    return result;
}

__device__ inline double edited_value(float y, const float* left, const double* w,
                                     int rank, int width, int j) {
    double v = y;
    for (int r=0; r<rank; ++r)
        if (w[r] != 0.0) v = fma(w[r], double(left[size_t(r)*width+j]), v);
    return v;
}

// error_flag is stable device storage, reset before the request, read at safe boundary.
// A nonzero flag invalidates the request and its adapter_proof; never grade it as bare.
template<class Input>
__global__ void factored_kernel(const Input* input, const float* left, const float* right,
        const float* gate, const float* tau, const Meta* device_meta, float* output,
        int input_width, int input_stride, int output_width, int* error_flag) {
    const Meta meta = *device_meta; // dynamic metadata, not captured host scalar arguments
    const int rank = meta.rank;
    if (rank == 0) return;
    if (blockDim.x != kThreads || rank < 0 || rank > kMaxRank || meta.mode < ALWAYS ||
            meta.mode > STEP || (meta.mode != ALWAYS && (!gate || !tau))) {
        if (threadIdx.x == 0) atomicExch(error_flag, 1);
        return;
    }
    const Input* x = input + size_t(blockIdx.x)*input_stride;
    float* y = output + size_t(blockIdx.x)*output_width;
    __shared__ double tmp[kThreads];
    __shared__ double weights[kMaxRank];
    __shared__ int any_active;
    __shared__ int bad;
    if (threadIdx.x == 0) { any_active=0; bad=0; }
    __syncthreads();
    double nx = 1.0;
    if (meta.mode != ALWAYS) {
        double e=0.0;
        for (int i=threadIdx.x; i<input_width; i+=kThreads) {
            double v=read_x(x[i]); e=fma(v,v,e);
        }
        nx=sqrt(sum_block(e,tmp));
        if (!isfinite(nx)) {
            if (threadIdx.x == 0) atomicExch(error_flag,1);
            return;
        }
        if (nx <= kNormEps) return;
    }
    for (int r=0;r<rank;++r) {
        double p=0.0,s=0.0;
        for (int i=threadIdx.x;i<input_width;i+=kThreads) {
            const double v=read_x(x[i]);
            p=fma(v,double(right[size_t(r)*input_width+i]),p);
            if (meta.mode != ALWAYS)
                s=fma(v,double(gate[size_t(r)*input_width+i]),s);
        }
        p=sum_block(p,tmp);
        double gamma=1.0;
        if (meta.mode != ALWAYS) {
            s=sum_block(s,tmp);
            if (!isfinite(s)) {
                if (threadIdx.x == 0) atomicExch(error_flag,1);
                return;
            }
            const double cosine=fmax(-1.0,fmin(1.0,s/nx));
            const double threshold=tau[r];
            gamma=meta.mode==STEP ? (cosine>threshold ? 1.0 : 0.0)
                                  : fmax(0.0,cosine-threshold);
        }
        if (threadIdx.x==0) {
            weights[r]=gamma*p;
            if (!isfinite(weights[r])) bad=1;
            if (weights[r]!=0.0) any_active=1;
        }
    }
    __syncthreads();
    if (bad) {
        if (threadIdx.x==0) atomicExch(error_flag,1);
        return;
    }
    if (!any_active) return; // bitwise no-op, even with preserve_norm=1; do NOT touch y

    // First pass: compute energy before/after without any output write. On a degenerate
    // norm-preserving edit, leave y unchanged instead of publishing a zero or NaN row.
    double eb=0.0,ea=0.0;
    for (int j=threadIdx.x;j<output_width;j+=kThreads) {
        const double a=y[j],b=edited_value(y[j],left,weights,rank,output_width,j);
        eb=fma(a,a,eb); ea=fma(b,b,ea);
    }
    eb=sum_block(eb,tmp); ea=sum_block(ea,tmp);
    if (!isfinite(eb) || !isfinite(ea)) {
        if (threadIdx.x==0) atomicExch(error_flag,1);
        return;
    }
    double scale=1.0;
    if (meta.preserve_norm) {
        if (eb<=kNormEps*kNormEps || ea<=kNormEps*kNormEps) return;
        scale=sqrt(eb/ea);
    }
    // Check cast-to-fp32 range before any write, even for an ungated legacy overlay.
    for (int j=threadIdx.x;j<output_width;j+=kThreads) {
        const double v=scale*edited_value(y[j],left,weights,rank,output_width,j);
        if (!isfinite(v) || fabs(v)>3.4028234663852886e38) atomicExch(&bad,1);
    }
    __syncthreads();
    if (bad) {
        if (threadIdx.x==0) atomicExch(error_flag,1);
        return;
    }
    for (int j=threadIdx.x;j<output_width;j+=kThreads)
        y[j]=static_cast<float>(scale*edited_value(y[j],left,weights,rank,output_width,j));
}
} // namespace selfedit_v2
