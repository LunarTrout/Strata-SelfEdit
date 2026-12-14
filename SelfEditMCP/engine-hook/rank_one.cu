// Runtime primitive: y <- y - alpha u (u^T y), one FP32 output row per block.
// The caller owns u and must keep it stable for the lifetime of the CUDA launch.
#include <cuda_runtime.h>
#include <cstddef>

namespace {
constexpr int threads = 256;

__global__ void apply_rank_one(float* output, const float* direction,
                               int width, int stride, float alpha) {
    float* row = output + static_cast<std::size_t>(blockIdx.x) * stride;
    __shared__ float partial[threads];
    float sum = 0.0f;
    for (int i = threadIdx.x; i < width; i += threads) {
        sum = fmaf(row[i], direction[i], sum);
    }
    partial[threadIdx.x] = sum;
    __syncthreads();
    for (int step = threads / 2; step != 0; step /= 2) {
        if (threadIdx.x < step) partial[threadIdx.x] += partial[threadIdx.x + step];
        __syncthreads();
    }
    const float scale = -alpha * partial[0];
    for (int i = threadIdx.x; i < width; i += threads) {
        row[i] = fmaf(scale, direction[i], row[i]);
    }
}
} // namespace

extern "C" cudaError_t strata_selfedit_apply(float* output, const float* direction,
                                              int rows, int width, int stride, float alpha,
                                              cudaStream_t stream) {
    if (alpha == 0.0f) return cudaSuccess;
    if (!output || !direction || rows <= 0 || width <= 0 || stride < width) {
        return cudaErrorInvalidValue;
    }
    apply_rank_one<<<rows, threads, 0, stream>>>(output, direction, width, stride, alpha);
    return cudaGetLastError();
}

