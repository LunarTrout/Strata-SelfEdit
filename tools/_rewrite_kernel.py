import pathlib

p = pathlib.Path("strata-test-src/engine/src/kernels/cuda/projection_diagnostic.cu")
t = p.read_text(encoding="utf-8")

old_helper = """    const float total = shared[0];"""
new_helper = """    const float total = shared[0];
    __syncthreads();"""
# helper already ends with return shared[0]; add barrier before returning
old_h = """        if (tid < step) shared[tid] += shared[tid + step];
        __syncthreads();
    }
    return shared[0];
}"""
new_h = """        if (tid < step) shared[tid] += shared[tid + step];
        __syncthreads();
    }
    const float total = shared[0];
    __syncthreads();  // no lane may refill the buffer while another still reads the result
    return total;
}"""
assert old_h in t, "helper anchor"
t = t.replace(old_h, new_h)

start = t.index("    // Canonical formula (TZ 3.1)")
end = t.index("    if (preserve_norm != 0 && energy_before > 0.0) {")
body = t[start:end]
new_body = """    // Canonical operator (TZ 3.1): every reduction is block-wide, all weights are computed before any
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
__global__ void factored_kernel_dead(const Input* input, const float* left, const float* right,
                                     const int* device_rank, float* output, int input_width,
                                     int input_stride, int output_width, const float* gate,
                                     const float* threshold, int gate_mode, int preserve_norm) {
"""
t = t[:start] + new_body + t[end:]

# remove the dead stub: from its signature to the closing brace of that function
s2 = t.index("template <class Input>\n__global__ void factored_kernel_dead(")
e2 = t.index("\n}\n", s2) + 3
t = t[:s2] + t[e2:]

if "MAX_RANK" in t and "constexpr int MAX_RANK" not in t:
    t = t.replace("constexpr int threads = 128;", "constexpr int threads = 128;\n    constexpr int MAX_RANK = 64;", 1)
p.write_text(t, encoding="utf-8")
print("kernel rewritten; MAX_RANK defined:", "constexpr int MAX_RANK" in t)