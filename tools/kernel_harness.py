"""GPU unit harness around the ACTUAL factored_kernel source (TZ 3.1 acceptance).

The kernel body is extracted verbatim from strata-test-src/engine/src/kernels/cuda/projection_diagnostic.cu
at build time, so the harness tests the shipped code rather than a hand-written copy. Expected rows come
from tools/factored_oracle.py (independent FP64 CPU implementation) and are compared element-wise.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "strata-test-src" / "engine" / "src" / "kernels" / "cuda" / "projection_diagnostic.cu"
WORK = ROOT / "trials" / "kernel-harness"


def extract_kernel(text: str) -> str:
    """Return the reduction helper plus the kernel, verbatim from the shipped source."""
    start = text.index("__device__ inline float reduce_shared")
    end = text.index("\n}\n", text.index("factored_kernel<<<", start)) if "factored_kernel<<<" in text[start:] else -1
    kernel_end = text.index("\ntemplate <class Input>\n__global__ void factored_kernel(", start)
    close = text.index("\n}\n", kernel_end)
    return text[start:close + 3]


STUBS = r"""
#include <cuda_runtime.h>
#include <cstdio>
#include <cmath>
#include <cstdint>
#include <vector>
template <class T> __device__ __host__ float as_float(T v);
__device__ __host__ float as_float(float v) { return v; }
struct __half_stub { unsigned short bits; };
__device__ __host__ float as_float(__half_stub h) {
    const uint32_t mantissa = h.bits & 0x7FFFu;
    const int exponent = static_cast<int>((h.bits >> 10) & 0x1Fu) - 15;
    if (exponent == -15) return static_cast<float>(mantissa) * 5.9604644775390625e-8f;
    if (exponent == 16) return 0.0f;
    return static_cast<float>(0x4000 | mantissa) * exp2f(static_cast<float>(exponent - 15));
}
typedef __half_stub half;
"""

RUNNER = r"""
int main() {
    const int din = 130, dout = 66, rows = 3;   // not multiples of 128 on purpose
    std::vector<float> x(rows * din), y(rows * dout), left(2 * dout), right(2 * din), gate(2 * din);
    std::vector<float> tau(2), out(rows * dout);
    FILE* f = fopen("harness_in.bin", "rb");
    fread(x.data(), sizeof(float), rows * din, f);
    fread(y.data(), sizeof(float), rows * dout, f);
    fread(left.data(), sizeof(float), 2 * dout, f);
    fread(right.data(), sizeof(float), 2 * din, f);
    fread(gate.data(), sizeof(float), 2 * din, f);
    fread(tau.data(), sizeof(float), 2, f);
    int mode = 0, preserve = 0, rank = 2;
    fread(&mode, sizeof(int), 1, f);
    fread(&preserve, sizeof(int), 1, f);
    fread(&rank, sizeof(int), 1, f);
    fclose(f);
    int* dev_rank = nullptr;
    cudaMalloc(&dev_rank, sizeof(int));
    cudaMemcpy(dev_rank, &rank, sizeof(int), cudaMemcpyHostToDevice);
    float *dx, *dy, *dl, *dr, *dg, *dt, *do_;
    cudaMalloc(&dx, rows * din * sizeof(float)); cudaMalloc(&dy, rows * dout * sizeof(float));
    cudaMalloc(&dl, 2 * dout * sizeof(float)); cudaMalloc(&dr, 2 * din * sizeof(float));
    cudaMalloc(&dg, 2 * din * sizeof(float)); cudaMalloc(&dt, 2 * sizeof(float));
    cudaMalloc(&do_, rows * dout * sizeof(float));
    cudaMemcpy(dx, x.data(), rows * din * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dy, y.data(), rows * dout * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dl, left.data(), 2 * dout * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dr, right.data(), 2 * din * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dg, gate.data(), 2 * din * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dt, tau.data(), 2 * sizeof(float), cudaMemcpyHostToDevice);
    factored_kernel<<<rows, 128>>>(dx, dl, dr, dev_rank, do_, din, din, dout, dg, dt, mode, preserve);
    cudaError_t err = cudaDeviceSynchronize();
    if (err != cudaSuccess) { printf("CUDA error: %s\n", cudaGetErrorString(err)); return 2; }
    cudaMemcpy(out.data(), do_, rows * dout * sizeof(float), cudaMemcpyDeviceToHost);
    FILE* g = fopen("harness_out.bin", "wb");
    fwrite(out.data(), sizeof(float), rows * dout, g);
    fclose(g);
    printf("ok\n");
    return 0;
}
"""


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    text = SRC.read_text(encoding="utf-8")
    tu = STUBS + extract_kernel(text) + RUNNER
    (WORK / "harness.cu").write_text(tu, encoding="ascii")
    nvcc_bat = r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
    cmd = f'call "{nvcc_bat}" >nul && nvcc -O2 -arch=sm_70 "{WORK}/harness.cu" -o "{WORK}/harness.exe"'
    done = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    print(json.dumps({"compile_rc": done.returncode, "stderr_tail": (done.stderr or "")[-300:]}))
    if done.returncode != 0:
        return
    import struct
    import numpy as np
    sys.path.insert(0, str(ROOT))
    from tools.factored_oracle import factored_edit

    din, dout, rows, rank = 130, 66, 3, 2
    rng = np.random.default_rng(7)
    x = rng.normal(size=(rows, din))
    y = rng.normal(size=(rows, dout))
    left = rng.normal(size=(rank, dout)) * 0.1
    right = rng.normal(size=(rank, din)) * 0.1
    gate = rng.normal(size=(rank, din))
    gate /= np.linalg.norm(gate, axis=1, keepdims=True)
    tau = np.array([0.05, -0.2])
    import os
    mode = int(os.environ.get("KH_MODE", "1"))
    preserve = int(os.environ.get("KH_PRESERVE", "1"))
    blob = b"".join(struct.pack("<%df" % a.size, *a.ravel()) for a in (x, y, left, right, gate, tau))
    blob += struct.pack("<3i", mode, preserve, rank)
    (WORK / "harness_in.bin").write_bytes(blob)

    run = subprocess.run([str(WORK / "harness.exe")], capture_output=True, text=True, cwd=str(WORK))
    result = {"run": run.stdout.strip(), "rc": run.returncode}
    if run.returncode == 0 and (WORK / "harness_out.bin").is_file():
        got = np.fromfile(WORK / "harness_out.bin", dtype="<f4")
        expected = np.array([factored_edit(x[r].tolist(), y[r].tolist(), left.tolist(), right.tolist(),
                                           gate=gate.tolist(), thresholds=tau.tolist(),
                                           mode=("always", "relu_cos", "step")[mode], preserve_norm=bool(preserve)) for r in range(rows)])
        diff = np.abs(got - expected.ravel())
        scale = max(float(np.abs(expected).max()), 1e-12)
        result["parity"] = {"max_abs": float(diff.max()), "max_rel": float(diff.max() / scale),
                            "rows": rows, "rank": rank, "mode": mode, "preserve_norm": bool(preserve)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()