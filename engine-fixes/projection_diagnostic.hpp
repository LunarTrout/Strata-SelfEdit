#pragma once

#include <cstdint>
#include <string>

namespace strata::projection_diagnostic {

#if defined(STRATA_SELFEDIT_CUDA)
// One scope per serial GEN request. The experimental stdio protocol owns the files.
struct Request {
    Request() = default;
    Request(const Request&) = delete;
    Request& operator=(const Request&) = delete;
    ~Request();
    bool begin(const std::string& manifest, std::string& error);
    bool complete() const;
};

bool configure_rank_one(const char* path, std::string& error);
bool set_rank_one(bool enabled, std::string& error);
bool reload_rank_one(const char* path, std::string& error);
bool set_multi(bool enabled, std::string& error);
bool reload_factored_multi(const char* path, std::string& error);
std::string factored_slots();
// Projection sites: each layer owns one slot per site, so an edit cannot reach a sibling projection.
enum Site { kAttnOutput = 0, kSsmOut, kShexpDown, kQsaValue, kRouterLogits, kSiteCount };
void apply_rank_one_f16(int64_t layer, Site site, int64_t rows, const uint16_t* input, int64_t input_width,
                        int64_t input_stride, float* output, int64_t output_width, void* stream);
void apply_rank_one_f32(int64_t layer, Site site, int64_t rows, const float* input, int64_t input_width,
                        float* output, int64_t output_width, void* stream);
// Apply an adapter only at its declared site (attn_output / ssm_out / ffn_down_shexp / qsa_value).
void apply_at_site(const std::string& site, int64_t layer, int64_t rows, const uint16_t* input,
                   int64_t input_width, int64_t input_stride, float* output, int64_t output_width,
                   void* stream);

void observe_state(const char* operation, int64_t layer, int64_t position,
                   float* values, int64_t width, void* stream);
void observe_state_rows(const char*, int64_t, int64_t, int64_t, float*, int64_t, void*);
void observe_routes(int64_t layer, int64_t first_position, int64_t count,
                    const int32_t* ids, const float* weights, int64_t top_k, void* stream);
void observe(const char* operation, int64_t layer, int64_t first_position, int64_t count,
             const uint16_t* input, int64_t input_width, int64_t input_stride,
             float* output, int64_t output_width, void* stream);
void observe_f32(const char* operation, int64_t layer, int64_t position,
                 const float* input, int64_t input_width, float* output, int64_t output_width, void* stream);

// Decode-time capture ring.  The verify window runs inside a CUDA graph, so host code cannot
// save a row there; the kernel below records the target layer/position into stable device
// memory, and the host reads it after the window (outside the graph).
void capture_init(int64_t input_width, int64_t output_width);
bool capture_arm(int64_t layer, int64_t position, std::string& error);
void capture_observe(int64_t layer, const int32_t* position, const float* input, int64_t input_width,
                     const float* output, int64_t output_width, void* stream);
bool capture_read(const char* prefix, std::string& error);
void capture_release();
#else
struct Request {
    bool begin(const std::string&, std::string& error) {
        error = "Projection diagnostics require CUDA.";
        return false;
    }
    bool complete() const { return false; }
};
inline bool configure_rank_one(const char*, std::string& error) {
    error = "Factored adapters require CUDA.";
    return false;
}
inline bool set_rank_one(bool, std::string& error) {
    error = "Factored adapters require CUDA.";
    return false;
}
inline bool reload_rank_one(const char*, std::string& error) { return set_rank_one(false, error); }
inline bool set_multi(bool, std::string& error) {
    error = "Factored adapters require CUDA.";
    return false;
}
inline bool reload_factored_multi(const char*, std::string& error) { return set_multi(false, error); }
inline std::string factored_slots() { return "-"; }
inline void apply_rank_one_f16(int64_t, Site, int64_t, const uint16_t*, int64_t, int64_t, float*, int64_t, void*) {}
inline void apply_rank_one_f32(int64_t, Site, int64_t, const float*, int64_t, float*, int64_t, void*) {}
inline void apply_at_site(const std::string&, int64_t, int64_t, const uint16_t*, int64_t, int64_t,
                          float*, int64_t, void*) {}
inline void observe_state(const char*, int64_t, int64_t, float*, int64_t, void*) {}
inline void observe_state_rows(const char*, int64_t, int64_t, int64_t, float*, int64_t, void*) {}
inline void observe_routes(int64_t, int64_t, int64_t, const int32_t*, const float*, int64_t, void*) {}
inline void observe(const char*, int64_t, int64_t, int64_t, const uint16_t*, int64_t, int64_t,
                    float*, int64_t, void*) {}
inline void observe_f32(const char*, int64_t, int64_t, const float*, int64_t, float*, int64_t, void*) {}
inline void capture_init(int64_t, int64_t) {}
inline bool capture_arm(int64_t, int64_t, std::string& error) { error = "Decode capture requires CUDA."; return false; }
inline void capture_observe(int64_t, const int32_t*, const float*, int64_t, const float*, int64_t, void*) {}
inline bool capture_read(const char*, std::string& error) { error = "Decode capture requires CUDA."; return false; }
inline void capture_release() {}
#endif

}  // namespace strata::projection_diagnostic
