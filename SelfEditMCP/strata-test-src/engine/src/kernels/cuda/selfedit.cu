// Runtime primitive: y <- y - alpha u (u^T y), one FP32 output row per block.
// The caller owns u and must keep it stable for the lifetime of the CUDA launch.
#include <cuda_runtime.h>
#include <cstddef>

namespace {
constexpr int threads = 256;

__global__ void apply_rank_one(float* output, const float* direction, const float* alpha_ptr,
                               const int* edit_on,
                               int width, int stride, int rows,
                               const int* probe_on, int* probe_count, float* probe_ring,
                               float* probe_row_before, float* probe_row_after, int probe_slots) {
    // Ring entry (5 floats): alpha, rows, enabled, dot_before, dot_after.  `enabled` is the
    // host-requested state at execution, so a "base" request is recorded as such.
    const int probe_flag = *probe_on;   // one broadcast load per launch
    const int edit_flag = *edit_on;
    float* row = output + static_cast<std::size_t>(blockIdx.x) * stride;
    __shared__ float partial[threads];
    __shared__ int slot;
    __shared__ float alpha_sh;
    if (threadIdx.x == 0) {
        alpha_sh = *alpha_ptr;
        slot = -1;
        if (probe_flag != 0 && blockIdx.x == 0) {
            const int idx = atomicAdd(probe_count, 1);
            if (idx >= 0 && idx < probe_slots) {
                slot = idx;
                probe_ring[(std::size_t) idx * 5 + 0] = alpha_sh;
                probe_ring[(std::size_t) idx * 5 + 1] = (float) rows;
                probe_ring[(std::size_t) idx * 5 + 2] = (float) edit_flag;
                probe_ring[(std::size_t) idx * 5 + 3] = 0.0f;
                probe_ring[(std::size_t) idx * 5 + 4] = 0.0f;
            }
        }
    }
    __syncthreads();
    if (probe_flag == 2) {
        // CAA-style mean: every row of every launch adds its pre-edit output to the accumulator.
        // The host divides by the total rows recorded in the ring and writes `.mean.f32`.
        for (int i = threadIdx.x; i < width; i += threads) {
            atomicAdd(&probe_row_before[i], row[i]);
        }
    }
    if (edit_flag == 0) return;   // base: the node runs and does nothing
    const float alpha = alpha_sh;
    const bool mine = probe_flag == 1 && blockIdx.x == 0 && slot >= 0;
    // alpha == 0 and no probe: nothing to do in any block.
    if (alpha == 0.0f && !mine) return;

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
    if (threadIdx.x == 0 && mine) probe_ring[(std::size_t) slot * 5 + 3] = partial[0];
    if (alpha != 0.0f) {
        const float scale = -alpha * partial[0];
        for (int i = threadIdx.x; i < width; i += threads) {
            if (mine && slot == 0) probe_row_before[i] = row[i];
            row[i] = fmaf(scale, direction[i], row[i]);
            if (mine && slot == 0) probe_row_after[i] = row[i];
        }
    } else if (mine && slot == 0) {
        // alpha == 0: the row is untouched, and both sides are the same bytes.
        for (int i = threadIdx.x; i < width; i += threads) {
            probe_row_before[i] = row[i];
            probe_row_after[i] = row[i];
        }
    }
    if (mine && threadIdx.x == 0) {
        float after = 0.0f;
        for (int i = 0; i < width; ++i) after = fmaf(row[i], direction[i], after);
        probe_ring[(std::size_t) slot * 5 + 4] = alpha == 0.0f ? probe_ring[(std::size_t) slot * 5 + 3] : after;
    }
}
} // namespace

extern "C" cudaError_t strata_selfedit_apply(float* output, const float* direction, const float* alpha,
                                              const int* edit_on,
                                              int rows, int width, int stride,
                                              const int* probe_on, int* probe_count, float* probe_ring,
                                              float* probe_row_before, float* probe_row_after, int probe_slots,
                                              cudaStream_t stream) {
    if (!output || !direction || !alpha || !edit_on || rows <= 0 || width <= 0 || stride < width) {
        return cudaErrorInvalidValue;
    }
    apply_rank_one<<<rows, threads, 0, stream>>>(output, direction, alpha, edit_on, width, stride, rows,
                                                probe_on, probe_count, probe_ring,
                                                probe_row_before, probe_row_after, probe_slots);
    return cudaGetLastError();
}



#include "strata/core/selfedit.hpp"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <stdexcept>
#include <vector>

namespace strata::selfedit {
namespace {
int selected_layer = -1;
int output_width = 0;
float host_strength = 0.0f;
bool ready = false;
float* device_direction = nullptr;
float* device_alpha = nullptr;
int* device_edit_on = nullptr;
int* device_probe_on = nullptr;
int* device_probe_count = nullptr;
float* device_probe_ring = nullptr;
float* device_probe_row_before = nullptr;
float* device_probe_row_after = nullptr;
constexpr int probe_slots = 64;
std::string probe_prefix;
int probe_mode = 1;   // 1 = row-0 before/after, 2 = mean of the pre-edit output over the request's rows

const char* cuda_text(cudaError_t rc) { return cudaGetErrorString(rc); }

bool write_file(const std::string& path, const void* data, std::size_t bytes) {
    std::FILE* f = std::fopen(path.c_str(), "wb");
    if (f == nullptr) return false;
    const bool ok = bytes == 0 || std::fwrite(data, 1, bytes, f) == bytes;
    std::fclose(f);
    return ok;
}
}   // namespace

bool configure(const char* path, std::string& error) {
    std::ifstream file(path);
    int layer = -1;
    int width = 0;
    float alpha = 0;
    if (!(file >> layer >> width >> alpha) || layer < 0 || width < 1 ||
        width > 32768 || !std::isfinite(alpha)) {
        error = "Invalid SelfEdit layer, output dimension or alpha.";
        return false;
    }
    std::vector<float> direction(width);
    double norm = 0;
    for (auto& coefficient : direction) {
        if (!(file >> coefficient) || !std::isfinite(coefficient)) {
            error = "Malformed SelfEdit direction.";
            return false;
        }
        norm += static_cast<double>(coefficient) * coefficient;
    }
    std::string extra;
    if (std::abs(norm - 1.0) > 1e-4 || file >> extra) {
        error = "SelfEdit direction must have unit norm and no trailing data.";
        return false;
    }
    // Every buffer is allocated once, before any graph capture: the captured nodes keep
    // these addresses, so the strength and the probe are data, not graph parameters.
    auto result = cudaMalloc(&device_direction, (size_t) width * sizeof(float));
    result = result == cudaSuccess ? cudaMemcpy(device_direction, direction.data(), (size_t) width * sizeof(float),
                                               cudaMemcpyHostToDevice)
                                   : result;
    result = result == cudaSuccess ? cudaMalloc(&device_alpha, sizeof(float)) : result;
    result = result == cudaSuccess ? cudaMemcpy(device_alpha, &alpha, sizeof(float), cudaMemcpyHostToDevice) : result;
    result = result == cudaSuccess ? cudaMalloc(&device_edit_on, sizeof(int)) : result;
    result = result == cudaSuccess ? cudaMalloc(&device_probe_on, sizeof(int)) : result;
    result = result == cudaSuccess ? cudaMalloc(&device_probe_count, sizeof(int)) : result;
    result = result == cudaSuccess ? cudaMalloc(&device_probe_ring, (size_t) probe_slots * 5 * sizeof(float)) : result;
    result = result == cudaSuccess ? cudaMalloc(&device_probe_row_before, (size_t) width * sizeof(float)) : result;
    result = result == cudaSuccess ? cudaMalloc(&device_probe_row_after, (size_t) width * sizeof(float)) : result;
    if (result != cudaSuccess) {
        error = cuda_text(result);
        return false;
    }
    int zero = 0;
    int one = 1;
    result = cudaMemcpy(device_edit_on, &one, sizeof(int), cudaMemcpyHostToDevice);
    result = result == cudaSuccess ? cudaMemcpy(device_probe_on, &zero, sizeof(int), cudaMemcpyHostToDevice) : result;
    result = result == cudaSuccess ? cudaMemcpy(device_probe_count, &zero, sizeof(int), cudaMemcpyHostToDevice) : result;
    if (result != cudaSuccess) {
        error = cuda_text(result);
        return false;
    }
    output_width = width;
    host_strength = alpha;
    selected_layer = layer;
    ready = true;
    std::fprintf(stderr, "strata selfedit: process-local QSA output layer %d, width %d, alpha %.6g "
                         "(device descriptor; probe slots %d)\n",
                 layer, width, alpha, probe_slots);
    return true;
}

bool configured() { return ready; }
float strength() { return host_strength; }
int layer() { return selected_layer; }
int width() { return output_width; }

bool reload(const char* path, std::string& error) {
    if (!ready) {
        error = "SelfEdit is not configured in this process.";
        return false;
    }
    std::ifstream file(path);
    int layer = -1;
    int width = 0;
    float alpha = 0;
    if (!(file >> layer >> width >> alpha) || layer < 0 || width < 1 ||
        width > 32768 || !std::isfinite(alpha)) {
        error = "Invalid SelfEdit layer, output dimension or alpha.";
        return false;
    }
    std::vector<float> direction(width);
    double norm = 0;
    for (auto& coefficient : direction) {
        if (!(file >> coefficient) || !std::isfinite(coefficient)) {
            error = "Malformed SelfEdit direction.";
            return false;
        }
        norm += static_cast<double>(coefficient) * coefficient;
    }
    std::string extra;
    if (std::abs(norm - 1.0) > 1e-4 || file >> extra) {
        error = "SelfEdit direction must have unit norm and no trailing data.";
        return false;
    }
    // The graphs were captured for one layer and one width; a different adapter cannot be
    // switched into this process without a restart.  Same layer + width: the direction is
    // rewritten in place, so the captured nodes keep pointing at it.
    if (layer != selected_layer) {
        error = "adapter targets layer " + std::to_string(layer) + "; this process captured graphs for layer " +
                std::to_string(selected_layer) + " (restart required)";
        return false;
    }
    if (width != output_width) {
        error = "adapter output width " + std::to_string(width) + " does not match the captured width " +
                std::to_string(output_width);
        return false;
    }
    auto result = cudaDeviceSynchronize();
    if (result == cudaSuccess)
        result = cudaMemcpy(device_direction, direction.data(), (size_t) width * sizeof(float),
                            cudaMemcpyHostToDevice);
    if (result == cudaSuccess) result = cudaMemcpy(device_alpha, &alpha, sizeof(float), cudaMemcpyHostToDevice);
    int one = 1;
    if (result == cudaSuccess) result = cudaMemcpy(device_edit_on, &one, sizeof(int), cudaMemcpyHostToDevice);
    if (result != cudaSuccess) {
        error = cuda_text(result);
        return false;
    }
    host_strength = alpha;
    std::fprintf(stderr, "strata selfedit: adapter reloaded in place: layer %d, width %d, alpha %.6g\n",
                 layer, width, alpha);
    return true;
}

bool set_enabled(bool on, std::string& error) {
    if (!ready) {
        error = "SelfEdit is not configured in this process.";
        return false;
    }
    auto result = cudaDeviceSynchronize();
    int value = on ? 1 : 0;
    if (result == cudaSuccess) result = cudaMemcpy(device_edit_on, &value, sizeof(int), cudaMemcpyHostToDevice);
    if (result != cudaSuccess) {
        error = cuda_text(result);
        return false;
    }
    return true;
}

bool set_strength(float alpha, std::string& error) {
    if (!ready) {
        error = "SelfEdit is not configured in this process.";
        return false;
    }
    if (!std::isfinite(alpha)) {
        error = "SelfEdit strength must be finite.";
        return false;
    }
    // Between requests nothing runs; the synchronise makes the new value final before the
    // next graph replay reads it.
    auto result = cudaDeviceSynchronize();
    if (result == cudaSuccess) result = cudaMemcpy(device_alpha, &alpha, sizeof(float), cudaMemcpyHostToDevice);
    int one = 1;
    if (result == cudaSuccess) result = cudaMemcpy(device_edit_on, &one, sizeof(int), cudaMemcpyHostToDevice);
    if (result != cudaSuccess) {
        error = cuda_text(result);
        return false;
    }
    host_strength = alpha;
    return true;
}

bool probe_begin(const char* prefix, std::string& error) {
    if (!ready) {
        error = "SelfEdit is not configured in this process.";
        return false;
    }
    if (prefix == nullptr || prefix[0] == '\0') {
        error = "SelfEdit probe needs a file prefix.";
        return false;
    }
    auto result = cudaDeviceSynchronize();
    const char* mean_env = std::getenv("STRATA_SELFEDIT_PROBE_MEAN");
    probe_mode = (mean_env != nullptr && mean_env[0] == '1') ? 2 : 1;
    int zero = 0;
    if (result == cudaSuccess) result = cudaMemcpy(device_probe_count, &zero, sizeof(int), cudaMemcpyHostToDevice);
    if (result == cudaSuccess && probe_mode == 2)
        result = cudaMemset(device_probe_row_before, 0, (size_t) output_width * sizeof(float));
    int mode = probe_mode;
    if (result == cudaSuccess) result = cudaMemcpy(device_probe_on, &mode, sizeof(int), cudaMemcpyHostToDevice);
    if (result != cudaSuccess) {
        error = cuda_text(result);
        return false;
    }
    probe_prefix = prefix;
    return true;
}

bool probe_end(std::string& error) {
    if (!ready || probe_prefix.empty()) return true;   // nothing armed: a no-op
    int zero = 0, count = 0;
    auto result = cudaMemcpy(device_probe_on, &zero, sizeof(int), cudaMemcpyHostToDevice);   // stop new records
    if (result == cudaSuccess) result = cudaDeviceSynchronize();
    if (result == cudaSuccess) result = cudaMemcpy(&count, device_probe_count, sizeof(int), cudaMemcpyDeviceToHost);
    if (result != cudaSuccess) {
        error = cuda_text(result);
        probe_prefix.clear();
        return false;
    }
    if (count < 0) count = 0;
    if (count > probe_slots) count = probe_slots;
    std::vector<float> ring((size_t) probe_slots * 5, 0.0f);
    if (count > 0) {
        result = cudaMemcpy(ring.data(), device_probe_ring, (size_t) count * 5 * sizeof(float),
                            cudaMemcpyDeviceToHost);
        if (result != cudaSuccess) {
            error = cuda_text(result);
            probe_prefix.clear();
            return false;
        }
    }
    std::vector<float> before((size_t) output_width, 0.0f), after((size_t) output_width, 0.0f);
    if (count > 0) {
        result = cudaMemcpy(before.data(), device_probe_row_before, (size_t) output_width * sizeof(float),
                            cudaMemcpyDeviceToHost);
        if (result == cudaSuccess)
            result = cudaMemcpy(after.data(), device_probe_row_after, (size_t) output_width * sizeof(float),
                                cudaMemcpyDeviceToHost);
        if (result != cudaSuccess) {
            error = cuda_text(result);
            probe_prefix.clear();
            return false;
        }
    }
    if (probe_mode == 2 && count > 0) {
        long long total_rows = 0;
        for (int i = 0; i < count; ++i) total_rows += (long long) ring[(size_t) i * 5 + 1];
        if (total_rows > 0) {
            for (float& value : before) value /= (float) total_rows;
        }
    }
    std::string json = "{\"layer\": " + std::to_string(selected_layer) +
                       ", \"width\": " + std::to_string(output_width) +
                       ", \"executions\": " + std::to_string(count) + ",\n \"entries\": [";
    for (int i = 0; i < count; ++i) {
        if (i != 0) json += ",";
        json += "\n  {\"alpha\": " + std::to_string(ring[(size_t) i * 5 + 0]) +
                ", \"rows\": " + std::to_string((int) ring[(size_t) i * 5 + 1]) +
                ", \"enabled\": " + std::to_string((int) ring[(size_t) i * 5 + 2]) +
                ", \"dot_before\": " + std::to_string(ring[(size_t) i * 5 + 3]) +
                ", \"dot_after\": " + std::to_string(ring[(size_t) i * 5 + 4]) + "}";
    }
    json += count > 0 ? "\n ]}\n" : "]}\n";
    const bool ok = write_file(probe_prefix + ".ring.json", json.data(), json.size()) &&
                    (count == 0 || (probe_mode == 2
                        ? write_file(probe_prefix + ".mean.f32", before.data(), before.size() * sizeof(float))
                        : (write_file(probe_prefix + ".row0.before.f32", before.data(), before.size() * sizeof(float)) &&
                           write_file(probe_prefix + ".row0.after.f32", after.data(), after.size() * sizeof(float)))));
    if (!ok) {
        error = "Cannot write the SelfEdit probe files under " + probe_prefix;
        probe_prefix.clear();
        return false;
    }
    std::fprintf(stderr, "strata selfedit: probe %s: %d execution(s) of layer %d recorded\n",
                 probe_prefix.c_str(), count, selected_layer);
    probe_prefix.clear();
    return true;
}

void apply(long long layer, float* rows, int count, int width, void* stream) {
    if (!ready || layer != selected_layer) return;
    if (width != output_width) throw std::runtime_error("SelfEdit projection width mismatch.");
    // Always launched once configured - even at alpha 0 - because a captured graph must hold
    // the node: the strength is read from device memory at execution, never baked in.
    const auto rc = strata_selfedit_apply(rows, device_direction, device_alpha, device_edit_on, count, width, width,
                                          device_probe_on, device_probe_count, device_probe_ring,
                                          device_probe_row_before, device_probe_row_after, probe_slots,
                                          reinterpret_cast<cudaStream_t>(stream));
    if (rc != cudaSuccess) throw std::runtime_error(cudaGetErrorString(rc));
}
}
