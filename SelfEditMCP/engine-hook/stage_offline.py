from pathlib import Path
import sys
root = Path(sys.argv[1]) / "engine"

def edit(rel, old, new):
    path = root / rel
    raw = path.read_text(encoding="utf-8")

    if raw.count(old) != 1:
        raise RuntimeError(f"Expected exactly one insertion point: {rel}: {old[:80]!r}")
    path.write_text(raw.replace(old, new), encoding="utf-8")

edit("cmake/strata_gpu_engine.cmake", 'if(STRATA_ENABLE_CUDA OR STRATA_ENABLE_HIP)\n  add_library(strata_core',
     """if(STRATA_ENABLE_CUDA)
  add_compile_definitions(STRATA_SELFEDIT_CUDA)
endif()
if(STRATA_ENABLE_CUDA OR STRATA_ENABLE_HIP)
  add_library(strata_core""")
edit("cmake/strata_gpu_engine.cmake", "src/kernels/cuda/elementwise.cu\n",
     "src/kernels/cuda/elementwise.cu\n                          $<$<BOOL:${STRATA_ENABLE_CUDA}>:src/kernels/cuda/selfedit.cu>\n")
for rel in ("src/program/generate.cpp", "src/core/verify.cpp", "src/core/layer.cpp", "src/prefill/prefill.cpp"):
    path = root / rel
    path.write_bytes(b'#include "strata/core/selfedit.hpp"\n' + path.read_bytes())

needle = "    const bool nib_asked ="
edit("src/program/generate.cpp", needle,
     '''    if (const char* edit_file = std::getenv("STRATA_SELFEDIT_FILE")) {
        int devices = 0;
        if (o.serve || !native_pack || cudaGetDeviceCount(&devices) != cudaSuccess || devices != 1) {
            std::fprintf(stderr, "SelfEdit prototype requires a single visible CUDA GPU, native pack and offline generation.\\n");
            return 2;
        }
        std::string edit_error;
        if (!strata::selfedit::configure(edit_file, edit_error)) {
            std::fprintf(stderr, "SelfEdit: %s\\n", edit_error.c_str());
            return 2;
        }
    }
''' + needle)
needle = "mm(wo, bo_ + tb * N, (int) (NH * HD), (int) N);"
edit("src/core/verify.cpp", needle, needle + "\n                strata::selfedit::apply(l, bo_ + tb * N, te - tb, (int) N, cs);")
for args in (", 0, ld_a", ""):
    needle = f'if (!native_proj(m.gemm, wo, m.attn_h, m.bo, T, v.name("attn_output.weight"), err{args})) return false;'
    edit("src/prefill/prefill.cpp", needle, needle + "\n                    strata::selfedit::apply(l, m.bo, T, (int) wo->ne1, m.cs);")
needle = "f_o, stream);\n}    return true;}\n// ================================ THE DOORBELL"
edit("src/core/layer.cpp", needle, "f_o, stream);\n}\n    strata::selfedit::apply(layer, out, 1, (int) g.n_embd, stream);\n    return true;}\n// ================================ THE DOORBELL")

