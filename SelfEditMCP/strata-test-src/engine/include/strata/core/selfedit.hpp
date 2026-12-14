#pragma once

#include <string>

namespace strata::selfedit {
#if defined(STRATA_SELFEDIT_CUDA)
bool configure(const char* path, std::string& error);
bool configured();
float strength();
int layer();
int width();
bool reload(const char* path, std::string& error);
bool set_enabled(bool on, std::string& error);
bool set_strength(float alpha, std::string& error);
bool probe_begin(const char* prefix, std::string& error);
bool probe_end(std::string& error);
void apply(long long layer, float* rows, int count, int width, void* stream);
#else
inline bool configure(const char*, std::string& error) {
    error = "SelfEdit requires the experimental CUDA build.";
    return false;
}
inline bool configured() { return false; }
inline float strength() { return 0.0f; }
inline int layer() { return -1; }
inline int width() { return 0; }
inline bool reload(const char*, std::string& error) {
    error = "SelfEdit requires the experimental CUDA build.";
    return false;
}
inline bool set_enabled(bool, std::string& error) {
    error = "SelfEdit requires the experimental CUDA build.";
    return false;
}
inline bool set_strength(float, std::string& error) {
    error = "SelfEdit requires the experimental CUDA build.";
    return false;
}
inline bool probe_begin(const char*, std::string& error) {
    error = "SelfEdit requires the experimental CUDA build.";
    return false;
}
inline bool probe_end(std::string&) { return true; }
inline void apply(long long, float*, int, int, void*) {}
#endif
}

