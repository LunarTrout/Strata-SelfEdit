#include "strata/core/projection_diagnostic.hpp"
#include "strata/core/geometry.hpp"

#include <cuda_runtime.h>
#include <cuda_fp16.h>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <sstream>
#include <stdexcept>
#include <vector>

namespace strata::projection_diagnostic {
namespace {

struct Target {
    std::string operation;
    int64_t layer = -1;
    int64_t position = -1;
    std::string prefix;
    std::vector<float> donor;
    std::vector<float> left;
    std::vector<float> right;
    bool seen = false;
};

std::vector<Target> targets;

std::vector<float> read_vector(const std::string& path, size_t max_values) {
    std::ifstream file(path, std::ios::binary | std::ios::ate);
    const auto size = static_cast<std::streamoff>(file.tellg());
    if (size <= 0 || size > static_cast<std::streamoff>(max_values * sizeof(float)) ||
        size % sizeof(float) != 0) throw std::runtime_error("Invalid diagnostic vector size.");
    std::vector<float> values(static_cast<size_t>(size) / sizeof(float));
    file.seekg(0);
    if (!file.read(reinterpret_cast<char*>(values.data()), size) ||
        !std::all_of(values.begin(), values.end(), [](float x) { return std::isfinite(x); })) {
        throw std::runtime_error("Cannot read a finite diagnostic vector.");
    }
    return values;
}

void check(cudaError_t result) {
    if (result != cudaSuccess) throw std::runtime_error(cudaGetErrorString(result));
}

void synchronize(void* stream_ptr) {
    auto stream = reinterpret_cast<cudaStream_t>(stream_ptr);
    cudaStreamCaptureStatus capture = cudaStreamCaptureStatusNone;
    check(cudaStreamIsCapturing(stream, &capture));
    if (capture != cudaStreamCaptureStatusNone)
        throw std::runtime_error("Projection diagnostic requires uncaptured prefill.");
    check(cudaStreamSynchronize(stream));
}

template <class T>
std::vector<T> read_device(const T* values, int64_t width) {
    std::vector<T> host(static_cast<size_t>(width));
    check(cudaMemcpy(host.data(), values, host.size() * sizeof(T), cudaMemcpyDeviceToHost));
    return host;
}

template <class T>
void save(const std::string& path, const std::vector<T>& values) {
    std::ofstream file(path, std::ios::binary);
    if (!file.write(reinterpret_cast<const char*>(values.data()), values.size() * sizeof(T)))
        throw std::runtime_error("Cannot write projection diagnostic artifact.");
}

void write_output(Target& target, float* ptr, const std::vector<float>& values) {
    if (!std::all_of(values.begin(), values.end(), [](float x) { return std::isfinite(x); }))
        throw std::runtime_error("Nonfinite diagnostic patch.");
    check(cudaMemcpy(ptr, values.data(), values.size() * sizeof(float), cudaMemcpyHostToDevice));
    save(target.prefix + ".after.f32", values);
}

float decode_half(uint16_t bits) {
    const int exponent = (bits >> 10) & 31;
    const int fraction = bits & 1023;
    if (exponent == 31) throw std::runtime_error("Nonfinite projection input.");
    const float magnitude = exponent == 0 ? std::ldexp(float(fraction), -24)
                                         : std::ldexp(float(1024 + fraction), exponent - 25);
    return bits & 0x8000 ? -magnitude : magnitude;
}

}  // namespace

Request::~Request() { targets.clear(); }

bool Request::begin(const std::string& manifest, std::string& error) {
    std::ifstream file(manifest);
    std::string line;
    try {
        while (std::getline(file, line)) {
            if (line.empty()) continue;
            Target target;
            std::string edit, left_path, right_path, trailing;
            std::istringstream row(line);
            if (!(row >> target.operation >> target.layer >> target.position >> target.prefix >> edit) ||
                target.layer < 0 || target.position < 0 || targets.size() >= 32)
                throw std::runtime_error("Invalid diagnostic row or more than 32 targets.");
            if (std::any_of(targets.begin(), targets.end(), [&](const Target& old) {
                return old.prefix == target.prefix ||
                       (old.operation == target.operation && old.layer == target.layer && old.position == target.position);
            })) throw std::runtime_error("Duplicate diagnostic target or artifact prefix.");
            const bool projection = target.operation == "qsa_output" || target.operation == "ssm_output" ||
                                    target.operation == "qsa_query" || target.operation == "qsa_key" ||
                                    target.operation == "qsa_value" || target.operation == "gdn_qkv" ||
                                    target.operation == "gdn_gate" || target.operation == "moe_shared_output";
            if (edit == "rank1") {
                if (!projection || !(row >> left_path >> right_path))
                    throw std::runtime_error("Rank-one requires a projection and both factor files.");
                target.left = read_vector(left_path, 65536);
                target.right = read_vector(right_path, 65536);
            } else if (edit != "-") {
                if (target.operation == "moe_route") throw std::runtime_error("Selected routes are read-only. Patch router logits.");
                target.donor = read_vector(edit, 1 << 22);
            }
            if (row >> trailing) throw std::runtime_error("Unexpected diagnostic row field.");
            targets.push_back(std::move(target));
        }
        if (targets.empty()) throw std::runtime_error("Missing or empty diagnostic manifest.");
    } catch (const std::exception& exc) {
        targets.clear();
        error = exc.what();
        return false;
    }
    return true;
}

bool Request::complete() const {
    return !targets.empty() && std::all_of(targets.begin(), targets.end(), [](const Target& t) { return t.seen; });
}

void observe(const char* operation, int64_t layer, int64_t first_position, int64_t count,
             const uint16_t* input, int64_t input_width, int64_t input_stride,
             float* output, int64_t output_width, void* stream) {
    for (auto& target : targets) {
        if (target.layer != layer || target.operation != operation) continue;
        const auto row = target.position - first_position;
        if (row < 0 || row >= count) continue;
        const auto out_width = static_cast<size_t>(output_width);
        if (target.seen || input_stride < input_width || !input || !output ||
            (!target.donor.empty() && target.donor.size() != out_width) ||
            (!target.left.empty() && (target.left.size() != out_width ||
                                      target.right.size() != static_cast<size_t>(input_width))))
            throw std::runtime_error("Incompatible or duplicated projection diagnostic target.");
        synchronize(stream);
        const auto x = read_device(input + row * input_stride, input_width);
        float* destination = output + row * output_width;
        const auto y = read_device(destination, output_width);
        save(target.prefix + ".input.u16", x);
        save(target.prefix + ".before.f32", y);
        if (!target.donor.empty()) write_output(target, destination, target.donor);
        if (!target.left.empty()) {
            double gain = 0;
            for (size_t i = 0; i < x.size(); ++i) gain += double(decode_half(x[i])) * target.right[i];
            auto edited = y;
            for (size_t i = 0; i < y.size(); ++i)
                edited[i] = static_cast<float>(y[i] + gain * target.left[i]);
            write_output(target, destination, edited);
        }
        target.seen = true;
    }
}

void observe_f32(const char* operation, int64_t layer, int64_t position,
                 const float* input, int64_t input_width, float* output, int64_t output_width, void* stream) {
    for (auto& target : targets) {
        if (target.layer != layer || target.operation != operation) continue;
        if (target.position != position) {
            std::fprintf(stderr, "observe_f32 miss %s L=%lld pos=%lld want=%lld\n", operation,
                         static_cast<long long>(layer), static_cast<long long>(position),
                         static_cast<long long>(target.position));
            continue;
        }
        if (target.seen || !input || !output || input_width <= 0 || output_width <= 0 ||
            (!target.donor.empty() && target.donor.size() != static_cast<size_t>(output_width)) ||
            (!target.left.empty() && (target.left.size() != static_cast<size_t>(output_width) ||
                                      target.right.size() != static_cast<size_t>(input_width))))
            throw std::runtime_error("Incompatible or duplicated decode projection diagnostic target.");
        synchronize(stream);
        const auto x = read_device(input, input_width);
        save(target.prefix + ".input.f32", x);
        save(target.prefix + ".before.f32", read_device(output, output_width));
        if (!target.donor.empty()) write_output(target, output, target.donor);
        // Rank one must work here too: ignoring target.left made every f32 decode edit silently a no-op.
        if (!target.left.empty()) {
            const auto y = read_device(output, output_width);
            double gain = 0;
            for (size_t i = 0; i < x.size(); ++i) gain += double(x[i]) * target.right[i];
            auto edited = y;
            for (size_t i = 0; i < y.size(); ++i)
                edited[i] = static_cast<float>(y[i] + gain * target.left[i]);
            write_output(target, output, edited);
        }
        target.seen = true;
    }
}

namespace {
struct DecodeCapture {
    static constexpr int kSlots = 8;
    int64_t max_input_width = 0;
    int64_t input_width = 0;
    int64_t output_width = 0;
    int32_t* target = nullptr;
    float* ring = nullptr;
    int32_t* count = nullptr;
};
DecodeCapture capture;

__global__ void capture_kernel(int64_t layer, const int32_t* position, const float* input, int input_width,
                               const float* output, int output_width, int32_t* target, float* ring,
                               int32_t* count) {
    if (target == nullptr || position == nullptr || target[0] != layer || target[1] != *position) return;
    // Only thread 0 claims a slot; the whole block must write into that single slot.
    __shared__ int claimed_slot;
    if (threadIdx.x == 0) claimed_slot = atomicAdd(count, 1);
    __syncthreads();
    if (claimed_slot >= DecodeCapture::kSlots) return;
    float* base = ring + static_cast<size_t>(claimed_slot % DecodeCapture::kSlots) *
                             static_cast<size_t>(input_width + output_width);
    for (int i = threadIdx.x; i < input_width; i += blockDim.x) base[i] = input[i];
    for (int i = threadIdx.x; i < output_width; i += blockDim.x)
        base[input_width + i] = output[i];
}
}  // namespace

void capture_init(int64_t input_width, int64_t output_width) {
    if (capture.ring != nullptr || input_width <= 0 || output_width <= 0) return;
    int32_t off[2] = {-1, -1};
    capture.max_input_width = input_width;
    capture.output_width = output_width;
    if (cudaMalloc(&capture.target, sizeof off) != cudaSuccess ||
        cudaMemcpy(capture.target, off, sizeof off, cudaMemcpyHostToDevice) != cudaSuccess ||
        cudaMalloc(&capture.ring, static_cast<size_t>(DecodeCapture::kSlots) *
                                      static_cast<size_t>(input_width + output_width) * sizeof(float)) != cudaSuccess ||
        cudaMalloc(&capture.count, sizeof(int32_t)) != cudaSuccess ||
        cudaMemset(capture.count, 0, sizeof(int32_t)) != cudaSuccess) {
        if (capture.target) cudaFree(capture.target);
        if (capture.ring) cudaFree(capture.ring);
        if (capture.count) cudaFree(capture.count);
        capture = {};
    }
}

bool capture_arm(int64_t layer, int64_t position, std::string& error) {
    if (capture.ring == nullptr) { error = "Decode capture ring is not initialized."; return false; }
    const auto& g = strata::core::kCompiledGeometry;
    if (layer < 0 || layer >= g.n_layers || position < 0 || position > INT32_MAX) {
        error = "Decode capture layer or position is outside the compiled model.";
        return false;
    }
    try {
        const int32_t target[2] = {static_cast<int32_t>(layer), static_cast<int32_t>(position)};
        check(cudaMemcpy(capture.target, target, sizeof target, cudaMemcpyHostToDevice));
        check(cudaMemset(capture.count, 0, sizeof(int32_t)));
        capture.input_width = strata::core::is_qsa_layer(g, layer) ? g.n_head * g.head_dim : g.ssm_value_dim;
        // Zero the slot that will receive this capture so no stale/uninitialized VRAM survives.
        const auto row_floats = static_cast<size_t>(capture.input_width + capture.output_width);
        check(cudaMemset(capture.ring, 0, row_floats * sizeof(float)));
        return true;
    } catch (const std::exception& exc) {
        error = exc.what();
        return false;
    }
}

void capture_observe(int64_t layer, const int32_t* position, const float* input, int64_t input_width,
                     const float* output, int64_t output_width, void* stream) {
    if (capture.ring == nullptr || input_width > capture.max_input_width || output_width != capture.output_width)
        return;
    if (input_width != capture.input_width) return;
    capture_kernel<<<1, 128, 0, reinterpret_cast<cudaStream_t>(stream)>>>(
        layer, position, input, static_cast<int>(input_width), output, static_cast<int>(output_width),
        capture.target, capture.ring, capture.count);
    cudaGetLastError();
}

bool capture_read(const char* prefix, std::string& error) {
    if (capture.ring == nullptr || prefix == nullptr || *prefix == '\0') {
        error = "Decode capture ring is not initialized.";
        return false;
    }
    try {
        int32_t count = 0;
        check(cudaDeviceSynchronize());
        check(cudaMemcpy(&count, capture.count, sizeof count, cudaMemcpyDeviceToHost));
        if (count <= 0) { error = "Decode capture target was not executed."; return false; }
        if (count != 1) {
            error = "Decode capture fired " + std::to_string(count) + " times; ring is ambiguous, capture rejected.";
            return false;
        }
        std::vector<float> row(static_cast<size_t>(capture.input_width + capture.output_width));
        check(cudaMemcpy(row.data(), capture.ring, row.size() * sizeof(float), cudaMemcpyDeviceToHost));
        const auto split = row.begin() + capture.input_width;
        save(std::string(prefix) + ".input.f32", std::vector<float>(row.begin(), split));
        save(std::string(prefix) + ".before.f32", std::vector<float>(split, row.end()));
        return true;
    } catch (const std::exception& exc) {
        error = exc.what();
        return false;
    }
}

void capture_release() {
    if (capture.target == nullptr) return;
    const int32_t off[2] = {-1, -1};
    cudaMemcpy(capture.target, off, sizeof off, cudaMemcpyHostToDevice);
    if (capture.count) cudaMemset(capture.count, 0, sizeof(int32_t));
}

void observe_state(const char* operation, int64_t layer, int64_t position,
                   float* values, int64_t width, void* stream) {
    for (auto& target : targets) {
        if (target.layer != layer || target.operation != operation || target.position != position) continue;
        if (target.seen || width <= 0 || (!target.donor.empty() && target.donor.size() != static_cast<size_t>(width)))
            throw std::runtime_error("Incompatible or duplicated state diagnostic target.");
        synchronize(stream);
        save(target.prefix + ".before.f32", read_device(values, width));
        if (!target.donor.empty()) write_output(target, values, target.donor);
        target.seen = true;
    }
}

void observe_state_rows(const char* operation, int64_t layer, int64_t first_position, int64_t count,
                        float* values, int64_t width, void* stream) {
    for (const auto& target : targets) {
        if (target.layer != layer || target.operation != operation) continue;
        const auto row = target.position - first_position;
        if (row >= 0 && row < count)
            observe_state(operation, layer, target.position, values + row * width, width, stream);
    }
}

void observe_routes(int64_t layer, int64_t first_position, int64_t count,
                    const int32_t* ids, const float* weights, int64_t top_k, void* stream) {
    for (auto& target : targets) {
        if (target.layer != layer || target.operation != "moe_route") continue;
        const auto row = target.position - first_position;
        if (row < 0 || row >= count) continue;
        if (target.seen) throw std::runtime_error("Duplicated route diagnostic target.");
        synchronize(stream);
        save(target.prefix + ".experts.i32", read_device(ids + row * top_k, top_k));
        save(target.prefix + ".weights.f32", read_device(weights + row * top_k, top_k));
        target.seen = true;
    }
}

namespace {

// Reference operator from engine-fixes/factored_v2_reference.cuh (TZ 3.1), inlined for the build.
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
}

struct FactoredAdapter {
    int64_t layer = -1;
    int64_t input_width = 0;
    int64_t output_width = 0;
    int64_t rank = 1;
    int64_t active_rank = 1;
    float* left = nullptr;
    float* right = nullptr;
    int* device_rank = nullptr;
    selfedit_v2::Meta* device_meta = nullptr;  // rank/mode/preserve_norm live on the device
    int* error_flag = nullptr;                 // stable storage; nonzero invalidates the request
    // Optional gated / norm-preserving slot state. Null or mode 0 keeps the old unconditional behaviour.
    float* gate = nullptr;      // rank x input_width detector directions
    float* threshold = nullptr; // rank scalar thresholds
    int gate_mode = 0;          // 0 linear, 1 relu-cosine, 2 hard step
    bool preserve_norm = false; // rescale the row back to its original L2 norm
    // Which projection site this adapter acts on: attn/ssm output today, shexp or qsa value later.
    std::string kind = "attn_output";
};
// Every projection site of a layer owns its own slot, so an edit declared for one site cannot reach
// another projection of the same layer (shared-expert down, attention value payload, attention output).
// Site and its enumerators come from the public header; redefining them here made every use ambiguous.
inline int site_index(int64_t layer, Site site) {
    return static_cast<int>(layer) * static_cast<int>(kSiteCount) + static_cast<int>(site);
}
constexpr int kFactoredSlots = static_cast<int>(strata::core::kCompiledGeometry.n_layers);
constexpr int kFactoredEntries = kFactoredSlots * static_cast<int>(kSiteCount);
FactoredAdapter factored[kFactoredEntries];
int factored_current = 0;
bool factored_multi_selected[kFactoredEntries]{};

__device__ float as_float(float value) { return value; }
__device__ float as_float(uint16_t value) { return __half2float(__ushort_as_half(value)); }

// Device helper: one reduction over the shared buffer, barriers around every step.
__device__ inline float reduce_shared(float* shared, int tid, double value) {
    shared[tid] = static_cast<float>(value);
    __syncthreads();
    for (int step = 64; step; step >>= 1) {
        if (tid < step) shared[tid] += shared[tid + step];
        __syncthreads();
    }
    const float total = shared[0];
    __syncthreads();  // no lane may refill the buffer while another still reads the result
    return total;
}

template <class Input>
__global__ void factored_kernel(const Input* input, const float* left, const float* right,
                                const int* device_rank, float* output, int input_width,
                                int input_stride, int output_width,
                                const float* gate = nullptr, const float* threshold = nullptr,
                                int gate_mode = 0, int preserve_norm = 0) {
    // The CUDA graph captures the buffer address. Rank is read on every launch.
    const int rank = *device_rank;
    if (rank == 0) return;
    constexpr int threads = 128;
    constexpr int MAX_RANK = 64;
    const auto* x = input + static_cast<size_t>(blockIdx.x) * input_stride;
    auto* y = output + static_cast<size_t>(blockIdx.x) * output_width;
    // Canonical operator (TZ 3.1): every reduction is block-wide, all weights are computed before any
    // write to y, and a degenerate norm-preserving edit is rejected before the output is touched.
    __shared__ float partial[threads];
    __shared__ float weights[MAX_RANK];
    double energy_before = 0.0;
    if (preserve_norm != 0) {
        for (int i = threadIdx.x; i < output_width; i += threads) energy_before += double(y[i]) * y[i];
    }
    const float before_total = preserve_norm != 0 ? reduce_shared(partial, threadIdx.x, energy_before) : 0.0f;
    double input_energy = 0.0;
    if (gate != nullptr && gate_mode != 0) {
        for (int i = threadIdx.x; i < input_width; i += threads) input_energy += double(as_float(x[i])) * as_float(x[i]);
    }
    const float input_norm = (gate != nullptr && gate_mode != 0)
                                 ? static_cast<float>(sqrt(reduce_shared(partial, threadIdx.x, input_energy)))
                                 : 0.0f;
    for (int r = 0; r < rank && r < MAX_RANK; ++r) {
        double dot = 0.0;
        for (int i = threadIdx.x; i < input_width; i += threads)
            dot += double(as_float(x[i])) * double(right[static_cast<size_t>(r) * input_width + i]);
        const float p = reduce_shared(partial, threadIdx.x, dot);
        float w = p;
        if (gate != nullptr && gate_mode != 0) {
            double align = 0.0;
            for (int i = threadIdx.x; i < input_width; i += threads)
                align += double(as_float(x[i])) * double(gate[static_cast<size_t>(r) * input_width + i]);
            const float c_raw = static_cast<float>(align) / (input_norm > 1e-12f ? input_norm : 1e-12f);
            const float c = c_raw < -1.0f ? -1.0f : (c_raw > 1.0f ? 1.0f : c_raw);
            const float limit = threshold[static_cast<size_t>(r)];
            const float q = gate_mode == 2 ? (c > limit ? 1.0f : 0.0f) : fmaxf(0.0f, c - limit);
            w = q * p;
        }
        if (threadIdx.x == r) weights[r] = w;
    }
    __syncthreads();
    int any_weight = 0;
    for (int r = 0; r < rank && r < MAX_RANK; ++r) if (weights[r] != 0.0f) any_weight = 1;
    // Zero-weight rows must leave the output bit-identical, before any rescale is considered.
    if (!any_weight) return;
    float scale = 1.0f;
    if (preserve_norm != 0) {
        if (!(before_total > 0.0f) || !isfinite(before_total)) return;
        double after = 0.0;
        for (int i = threadIdx.x; i < output_width; i += threads) {
            float acc = y[i];
            for (int r = 0; r < rank && r < MAX_RANK; ++r) acc += weights[r] * left[static_cast<size_t>(r) * output_width + i];
            after += double(acc) * double(acc);
        }
        const float after_total = reduce_shared(partial, threadIdx.x, after);
        if (!(after_total > 0.0f) || !isfinite(after_total)) return;
        scale = static_cast<float>(sqrt(before_total / after_total));
    }
    for (int i = threadIdx.x; i < output_width; i += threads) {
        float acc = y[i];
        for (int r = 0; r < rank && r < MAX_RANK; ++r) acc += weights[r] * left[static_cast<size_t>(r) * output_width + i];
        y[i] = acc * scale;
    }
}


template <class Input>
void apply_factored(int64_t layer, Site site, int64_t rows, const Input* input, int64_t input_width,
                    int64_t input_stride, float* output, int64_t output_width, void* stream) {
    if (layer < 0 || layer >= kFactoredSlots) return;
    const auto& adapter = factored[site_index(static_cast<int>(layer), site)];
    if (adapter.left == nullptr) return;
    if (input_width != adapter.input_width || output_width != adapter.output_width ||
        input_stride < input_width || !input || !output || rows <= 0)
        throw std::runtime_error("Factored adapter projection shape mismatch.");
    selfedit_v2::factored_kernel<<<static_cast<unsigned>(rows), selfedit_v2::kThreads, 0,
                                   reinterpret_cast<cudaStream_t>(stream)>>>(
        input, adapter.left, adapter.right, adapter.gate, adapter.threshold, adapter.device_meta, output,
        static_cast<int>(input_width), static_cast<int>(input_stride), static_cast<int>(output_width),
        adapter.error_flag);
    check(cudaGetLastError());
}
}  // namespace

bool configure_rank_one(const char* path, std::string& error) {
    // Configure every library line before the graphs capture; each line is one layer slot.
    try {
        std::ifstream file(path);
        std::string line;
        int slot = 0;
        while (std::getline(file, line)) {
            if (line.empty()) continue;
            std::istringstream row(line);
            std::string first, left_path, right_path, trailing;
            int64_t layer;
            if (!(row >> layer >> first) || layer < 0)
                throw std::runtime_error("Expected layer, optional rank and two factor paths for a factored adapter.");
            int64_t rank = 1;
            if (first.find_first_not_of("0123456789") == std::string::npos) {
                rank = std::stoll(first);
                if (!(row >> left_path >> right_path))
                    throw std::runtime_error("Expected two factor paths after the rank.");
            } else {
                left_path = first;
                if (!(row >> right_path))
                    throw std::runtime_error("Expected two factor paths for a factored adapter.");
            }
            // Without an explicit site the geometry decides: a QSA layer owns attn_output, others ssm_out.
            Site site = strata::core::is_qsa_layer(strata::core::kCompiledGeometry, layer) ? kAttnOutput : kSsmOut;
            if (row >> trailing) {
                if (trailing.rfind("site=", 0) != 0)
                    throw std::runtime_error("Unexpected field in the factored adapter descriptor.");
                const std::string name = trailing.substr(5);
                if (name == "attn_output") site = kAttnOutput;
                else if (name == "ssm_out") site = kSsmOut;
                else if (name == "ffn_down_shexp") site = kShexpDown;
                else if (name == "qsa_value") site = kQsaValue;
                else if (name == "moe_router_logits") site = kRouterLogits;
                else throw std::runtime_error("Unknown factored adapter site: " + name);
            }
            if (rank < 1 || rank > 64)
                throw std::runtime_error("Factored adapter rank must be in [1, 64] and end after the paths.");
            auto left = read_vector(left_path, 1 << 20), right = read_vector(right_path, 1 << 20);
            const auto& geometry = strata::core::kCompiledGeometry;
            const int entry = site_index(layer, site);
            if (layer >= geometry.n_layers || factored[entry].left != nullptr)
                throw std::runtime_error("Invalid or duplicate factored adapter layer/site.");
            const int64_t input_width = strata::core::is_qsa_layer(geometry, layer)
                ? geometry.n_head * geometry.head_dim : geometry.ssm_value_dim;
            if (site == kAttnOutput || site == kSsmOut) {
                if (left.size() != static_cast<size_t>(rank * geometry.n_embd) ||
                    right.size() != static_cast<size_t>(rank * input_width))
                    throw std::runtime_error("Factored runtime adapter requires a projection with matching dimensions.");
            } else if (left.empty() || right.empty() || left.size() % static_cast<size_t>(rank) ||
                       right.size() % static_cast<size_t>(rank)) {
                throw std::runtime_error("Site factors must split evenly by rank.");
            }
            auto& adapter = factored[entry];
            check(cudaMalloc(&adapter.left, left.size() * sizeof(float)));
            check(cudaMalloc(&adapter.right, right.size() * sizeof(float)));
            check(cudaMalloc(&adapter.device_rank, sizeof(int)));
            check(cudaMalloc(&adapter.device_meta, sizeof(selfedit_v2::Meta)));
            check(cudaMalloc(&adapter.error_flag, sizeof(int)));
            check(cudaMemset(adapter.error_flag, 0, sizeof(int)));
            check(cudaMemcpy(adapter.left, left.data(), left.size() * sizeof(float), cudaMemcpyHostToDevice));
            check(cudaMemcpy(adapter.right, right.data(), right.size() * sizeof(float), cudaMemcpyHostToDevice));
            check(cudaMemset(adapter.device_rank, 0, sizeof(int)));
            adapter.input_width = right.size() / rank;
            adapter.output_width = left.size() / rank;
            adapter.layer = layer;
            adapter.rank = rank;
            adapter.active_rank = 1;
            // factored_current indexes the per-site array, so it must hold the entry index, not the layer.
            if (slot == 0) factored_current = entry;
            ++slot;
        }
        if (slot == 0) throw std::runtime_error("Empty factored adapter file.");
        return true;
    } catch (const std::exception& exc) {
        for (auto& adapter : factored) {
            if (adapter.left) cudaFree(adapter.left);
            if (adapter.right) cudaFree(adapter.right);
            if (adapter.device_rank) cudaFree(adapter.device_rank);
    if (adapter.device_meta) cudaFree(adapter.device_meta);
    if (adapter.error_flag) cudaFree(adapter.error_flag);
            if (adapter.gate) cudaFree(adapter.gate);
            if (adapter.threshold) cudaFree(adapter.threshold);
            adapter = {};
        }
        error = exc.what();
        return false;
    }
}

std::string factored_slots() {
    static const char* names[kSiteCount] = {"attn_output", "ssm_out", "ffn_down_shexp", "qsa_value",
                                            "moe_router_logits"};
    std::string result;
    for (int i = 0; i < kFactoredEntries; ++i) {
        const auto& slot = factored[i];
        if (slot.left == nullptr) continue;
        if (!result.empty()) result += ',';
        result += std::to_string(slot.layer) + ':' + std::to_string(slot.rank) + ':' +
                  std::to_string(slot.input_width) + ':' + std::to_string(slot.output_width) + ':' +
                  names[static_cast<size_t>(i) % kSiteCount];
    }
    return result.empty() ? "-" : result;
}

bool set_rank_one(bool enabled, std::string& error) {
    auto& current = factored[factored_current];
    if (current.layer < 0) {
        error = "No factored adapter is configured.";
        return false;
    }
    try {
        check(cudaDeviceSynchronize());
        for (int i = 0; i < kFactoredEntries; ++i) {
            if (factored[i].device_rank == nullptr) continue;
            const int rank = (enabled && i == factored_current) ? static_cast<int>(factored[i].active_rank) : 0;
            check(cudaMemcpy(factored[i].device_rank, &rank, sizeof(int), cudaMemcpyHostToDevice));
        }
        return true;
    } catch (const std::exception& exc) {
        error = exc.what();
        return false;
    }
}

bool set_multi(bool enabled, std::string& error) {
    try {
        check(cudaDeviceSynchronize());
        for (int i = 0; i < kFactoredEntries; ++i) {
            if (factored[i].device_rank == nullptr) continue;
            const int rank = (enabled && factored_multi_selected[i]) ? static_cast<int>(factored[i].active_rank) : 0;
            check(cudaMemcpy(factored[i].device_rank, &rank, sizeof(int), cudaMemcpyHostToDevice));
        }
        return true;
    } catch (const std::exception& exc) {
        error = exc.what();
        return false;
    }
}

bool reload_rank_one(const char* path, std::string& error) {
    try {
        std::ifstream file(path);
        std::string line;
        std::getline(file, line);
        std::istringstream row(line);
        int64_t layer;
        std::string first, left_path, right_path, trailing;
        if (!(row >> layer >> first) || layer < 0)
            throw std::runtime_error("Expected a layer, optional rank and two factor paths.");
        int64_t rank = 1;
        if (first.find_first_not_of("0123456789") == std::string::npos) {
            rank = std::stoll(first);
            if (!(row >> left_path >> right_path))
                throw std::runtime_error("Expected two factor paths after the rank.");
        } else {
            left_path = first;
            if (!(row >> right_path))
                throw std::runtime_error("Expected two factor paths for a factored adapter.");
        }
        Site site = kAttnOutput;
        if (row >> trailing) {
            if (trailing.rfind("site=", 0) != 0)
                throw std::runtime_error("Unexpected field in the factored adapter descriptor.");
            const std::string name = trailing.substr(5);
            if (name == "attn_output") site = kAttnOutput;
            else if (name == "ssm_out") site = kSsmOut;
            else if (name == "ffn_down_shexp") site = kShexpDown;
            else if (name == "qsa_value") site = kQsaValue;
            else if (name == "moe_router_logits") site = kRouterLogits;
            else throw std::runtime_error("Unknown factored adapter site: " + name);
        }
        if (rank < 1)
            throw std::runtime_error("Factored adapter reload rank must be positive.");
        const int found = site_index(layer, site);
        if (factored[found].left == nullptr)
            throw std::runtime_error("Factored adapter layer/site is not configured at server startup.");
        auto& adapter = factored[found];
        if (rank > adapter.rank)
            throw std::runtime_error("Factored adapter reload rank must be within the configured maximum.");
        const auto left = read_vector(left_path, 1 << 20), right = read_vector(right_path, 1 << 20);
        if (left.size() != static_cast<size_t>(rank * adapter.output_width) ||
            right.size() != static_cast<size_t>(rank * adapter.input_width))
            throw std::runtime_error("Factored adapter shape mismatch.");
        check(cudaDeviceSynchronize());
        int off = 0;
        check(cudaMemcpy(adapter.device_rank, &off, sizeof(int), cudaMemcpyHostToDevice));
        check(cudaMemcpy(adapter.left, left.data(), left.size() * sizeof(float), cudaMemcpyHostToDevice));
        check(cudaMemcpy(adapter.right, right.data(), right.size() * sizeof(float), cudaMemcpyHostToDevice));
        adapter.active_rank = rank;
        factored_current = found;
        return true;
    } catch (const std::exception& exc) {
        error = exc.what();
        return false;
    }
}
bool reload_factored_multi(const char* path, std::string& error) {
    try {
        struct Staged {
            int slot;
            int64_t rank;
            std::vector<float> left, right;
            // Optional gate columns: a detector file, one threshold per factor and the gate mode.
            std::vector<float> gate;
            std::vector<float> threshold;
            int gate_mode = 0;
            bool preserve_norm = false;
            std::string site;
        };
        std::vector<Staged> staged;
        bool selected[kFactoredEntries]{};
        std::ifstream file(path);
        std::string line;
        while (std::getline(file, line)) {
            if (line.empty()) continue;
            std::istringstream row(line);
            int64_t layer;
            std::string first, left_path, right_path, trailing;
            if (!(row >> layer >> first) || layer < 0)
                throw std::runtime_error("Expected a layer, optional rank and two factor paths.");
            int64_t rank = 1;
            if (first.find_first_not_of("0123456789") == std::string::npos) {
                rank = std::stoll(first);
                if (!(row >> left_path >> right_path))
                    throw std::runtime_error("Expected two factor paths after the rank.");
            } else {
                left_path = first;
                if (!(row >> right_path))
                    throw std::runtime_error("Expected two factor paths for a factored adapter.");
            }
            int gate_mode = 0;
            int preserve_flag = 0;
            std::string gate_path, threshold_path, mode_token, norm_token;
            // Read the tail first and interpret it: peeking one token to detect a bare site column consumed
            // the gate mode of a gated row and produced "A gated factor needs a threshold path and a gate mode".
            std::vector<std::string> tail;
            while (row >> trailing) tail.push_back(trailing);
            std::string site;
            size_t index = 0;
            if (!tail.empty() && tail.front().rfind("site=", 0) == 0) { site = tail.front().substr(5); ++index; }
            const bool gated = index < tail.size();
            if (gated) {
                gate_path = tail[index++];
                if (index + 1 >= tail.size())
                    throw std::runtime_error("A gated factor needs a threshold path and a gate mode.");
                threshold_path = tail[index++];
                mode_token = tail[index++];
                gate_mode = std::atoi(mode_token.c_str());
                if (gate_mode < 0 || gate_mode > 2)
                    throw std::runtime_error("Gate mode must be 0, 1 or 2.");
                if (index < tail.size()) preserve_flag = std::atoi(tail[index++].c_str());
            }
            while (index < tail.size()) {
                if (tail[index].rfind("site=", 0) != 0)
                    throw std::runtime_error("Unexpected field in the factored adapter descriptor.");
                site = tail[index].substr(5);
                ++index;
            }
            if (!site.empty() && site != "attn_output" && site != "ssm_out" &&
                site != "ffn_down_shexp" && site != "qsa_value")
                throw std::runtime_error("Unknown factored adapter site.");
            if (rank < 1)
                throw std::runtime_error("Factored adapter reload rank must be positive.");
            const Site target = site.empty() ? kAttnOutput
                : (site == "ssm_out" ? kSsmOut : site == "ffn_down_shexp" ? kShexpDown
                   : site == "qsa_value" ? kQsaValue : kRouterLogits);
            const int found = site_index(layer, target);
            if (factored[found].left == nullptr)
                throw std::runtime_error("Factored adapter layer/site is not configured at server startup.");
            if (selected[found])
                throw std::runtime_error("Factored adapter descriptor contains a duplicate layer/site.");
            auto& adapter = factored[found];
            if (rank > adapter.rank)
                throw std::runtime_error("Factored adapter reload rank must be within the configured maximum.");
            auto left = read_vector(left_path, 1 << 20), right = read_vector(right_path, 1 << 20);
            if (left.size() != static_cast<size_t>(rank * adapter.output_width) ||
                right.size() != static_cast<size_t>(rank * adapter.input_width))
                throw std::runtime_error("Factored adapter shape mismatch.");
            Staged entry{found, rank, std::move(left), std::move(right), {}, {}, gate_mode,
                         preserve_flag != 0};
            if (!site.empty()) entry.site = site;
            if (gated) {
                auto gate = read_vector(gate_path, 1 << 20);
                auto limit = read_vector(threshold_path, 4096);
                if (gate.size() != static_cast<size_t>(rank * adapter.input_width) || limit.size() != static_cast<size_t>(rank))
                    throw std::runtime_error("Gate shape mismatch: rank x input_width and one threshold per factor.");
                entry.gate = std::move(gate);
                entry.threshold = std::move(limit);
            }
            selected[found] = true;
            staged.push_back(std::move(entry));
        }
        if (staged.empty()) throw std::runtime_error("Empty factored adapter file.");
        if (!set_multi(false, error)) return false;
        for (const auto& factors : staged) {
            auto& adapter = factored[factors.slot];
            check(cudaMemcpy(adapter.left, factors.left.data(), factors.left.size() * sizeof(float), cudaMemcpyHostToDevice));
            check(cudaMemcpy(adapter.right, factors.right.data(), factors.right.size() * sizeof(float), cudaMemcpyHostToDevice));
            if (!factors.gate.empty()) {
                // Startup configuration may not know about a gate; allocate it once here so the reload works.
                if (adapter.gate == nullptr)
                    check(cudaMalloc(&adapter.gate, factors.gate.size() * sizeof(float)));
                if (adapter.threshold == nullptr)
                    check(cudaMalloc(&adapter.threshold, factors.threshold.size() * sizeof(float)));
                check(cudaMemcpy(adapter.gate, factors.gate.data(), factors.gate.size() * sizeof(float), cudaMemcpyHostToDevice));
                check(cudaMemcpy(adapter.threshold, factors.threshold.data(), factors.threshold.size() * sizeof(float), cudaMemcpyHostToDevice));
                adapter.gate_mode = factors.gate_mode;
                adapter.preserve_norm = factors.preserve_norm;
            }
            if (!factors.site.empty()) adapter.kind = factors.site;
            adapter.active_rank = factors.rank;
        }
        std::copy_n(selected, kFactoredEntries, factored_multi_selected);
        return true;
    } catch (const std::exception& exc) {
        error = exc.what();
        return false;
    }
}
void apply_rank_one_f16(int64_t layer, Site site, int64_t rows, const uint16_t* input, int64_t input_width,
                        int64_t input_stride, float* output, int64_t output_width, void* stream) {
    apply_factored(layer, site, rows, input, input_width, input_stride, output, output_width, stream);
}
void apply_rank_one_f32(int64_t layer, Site site, int64_t rows, const float* input, int64_t input_width,
                        float* output, int64_t output_width, void* stream) {
    apply_factored(layer, site, rows, input, input_width, input_width, output, output_width, stream);
}

// Site-selective application: a configured adapter only fires at its declared site, so the shared
// per-layer buffers cannot leak an edit into another projection of the same layer.
void apply_at_site(const std::string& site, int64_t layer, int64_t rows, const uint16_t* input,
                   int64_t input_width, int64_t input_stride, float* output, int64_t output_width,
                   void* stream) {
    if (layer < 0 || layer >= kFactoredSlots) return;
    Site target = kAttnOutput;
    if (site == "ssm_out") target = kSsmOut;
    else if (site == "ffn_down_shexp") target = kShexpDown;
    else if (site == "qsa_value") target = kQsaValue;
    else if (site == "moe_router_logits") target = kRouterLogits;
    else if (site != "attn_output") throw std::runtime_error("Unknown projection site: " + site);
    apply_factored(layer, target, rows, input, input_width, input_stride, output, output_width, stream);
}

}  // namespace strata::projection_diagnostic
