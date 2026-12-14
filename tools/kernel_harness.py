"""GPU parity harness for the LIVE reference operator (TZ 3.1 acceptance).

Compiles selfedit_v2::factored_kernel extracted verbatim from the shipped source, feeds handcrafted rows
with index-distinct values, and compares the whole output against engine-fixes/gated_math_reference.py
apply_reference (independent FP64 oracle). Modes: always / relu_cos / step, preserve_norm on/off, ranks 1/2/4.
"""
from __future__ import annotations

import json
import os
import pathlib
import struct
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "engine-fixes"))

SRC = ROOT / "strata-test-src" / "engine" / "src" / "kernels" / "cuda" / "projection_diagnostic.cu"
WORK = ROOT / "trials" / "kernel-harness"
MODES = ("always", "relu_cos", "step")


def extract_namespace(text: str) -> str:
    start = text.index("namespace selfedit_v2 {")
    end = text.index("\nstruct FactoredAdapter {", start)
    return text[start:end]


STUBS = r"""
#include <cuda_runtime.h>
#include <cuda_fp16.h>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <vector>
"""

RUNNER = r"""
template <class Input>
void launch(const Input* input, const float* left, const float* right, const float* gate,
            const float* tau, selfedit_v2::Meta* meta, float* output, int din, int stride,
            int dout, int* flag, unsigned rows) {
    selfedit_v2::factored_kernel<<<rows, selfedit_v2::kThreads>>>(input, left, right, gate, tau, meta,
                                                                 output, din, stride, dout, flag);
}

int main() {
    const int din = 130, dout = 66, rows = 3;   // deliberately not multiples of 128
    std::vector<float> x(rows * din), y(rows * dout), left(64 * dout), right(64 * din), gate(64 * din);
    std::vector<float> tau(64);
    FILE* f = fopen("harness_in.bin", "rb");
    if (!f) { printf("no input\n"); return 2; }
    fread(x.data(), sizeof(float), rows * din, f);
    fread(y.data(), sizeof(float), rows * dout, f);
    int rank = 0, mode = 0, preserve = 0;
    fread(&rank, sizeof(int), 1, f);
    fread(left.data(), sizeof(float), rank * dout, f);
    fread(right.data(), sizeof(float), rank * din, f);
    fread(gate.data(), sizeof(float), rank * din, f);
    fread(tau.data(), sizeof(float), rank, f);
    fread(&mode, sizeof(int), 1, f);
    fread(&preserve, sizeof(int), 1, f);
    fclose(f);

    float *dx, *dy, *dl, *dr, *dg, *dt, *dout_buf;
    selfedit_v2::Meta* dmeta;
    int* flag;
    cudaMalloc(&dx, rows * din * sizeof(float));
    cudaMalloc(&dy, rows * dout * sizeof(float));
    cudaMalloc(&dl, rank * dout * sizeof(float));
    cudaMalloc(&dr, rank * din * sizeof(float));
    cudaMalloc(&dg, rank * din * sizeof(float));
    cudaMalloc(&dt, rank * sizeof(float));
    cudaMalloc(&dout_buf, rows * dout * sizeof(float));
    cudaMalloc(&dmeta, sizeof(selfedit_v2::Meta));
    cudaMalloc(&flag, sizeof(int));
    cudaMemcpy(dx, x.data(), rows * din * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dy, y.data(), rows * dout * sizeof(float), cudaMemcpyHostToDevice);
    // The operator edits the row in place, so the output buffer must start from y.
    cudaMemcpy(dout_buf, y.data(), rows * dout * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dl, left.data(), rank * dout * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dr, right.data(), rank * din * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dg, gate.data(), rank * din * sizeof(float), cudaMemcpyHostToDevice);
    cudaMemcpy(dt, tau.data(), rank * sizeof(float), cudaMemcpyHostToDevice);
    selfedit_v2::Meta meta{rank, mode, preserve};
    cudaMemcpy(dmeta, &meta, sizeof(meta), cudaMemcpyHostToDevice);
    cudaMemset(flag, 0, sizeof(int));

    float probe[4];
    cudaMemcpy(probe, dy, 4 * sizeof(float), cudaMemcpyDeviceToHost);
    printf("dy0 %.5f %.5f\n", probe[0], probe[1]);
    launch(dx, dl, dr, dg, dt, dmeta, dout_buf, din, din, dout, flag, rows);
    cudaError_t err = cudaDeviceSynchronize();
    if (err != cudaSuccess) { printf("CUDA error: %s\n", cudaGetErrorString(err)); return 3; }
    int host_flag = 0;
    cudaMemcpy(&host_flag, flag, sizeof(int), cudaMemcpyDeviceToHost);
    float post[4];
    cudaMemcpy(post, dout_buf, 4 * sizeof(float), cudaMemcpyDeviceToHost);
    printf("out0 %.5f %.5f\n", post[0], post[1]);
    std::vector<float> out(rows * dout);
    cudaMemcpy(out.data(), dout_buf, rows * dout * sizeof(float), cudaMemcpyDeviceToHost);
    FILE* g = fopen("harness_out.bin", "wb");
    fwrite(out.data(), sizeof(float), rows * dout, g);
    fclose(g);
    if (getenv("KH_FP16")) {
        // Second launch on the same buffers typed as half: the operator must agree after quantisation.
        // The reference reads half inputs through read_x(uint16_t), so feed raw half bits.
        std::vector<uint16_t> hx(rows * din), hy(rows * dout);
        std::vector<float> ho(rows * dout);  // the operator always writes fp32, whatever the input type
        for (int i = 0; i < rows * din; ++i) hx[i] = __half_as_ushort(__float2half(x[i]));
        for (int i = 0; i < rows * dout; ++i) hy[i] = __half_as_ushort(__float2half(y[i]));
        uint16_t *dhx, *dhy;
        float *dho;
        cudaMalloc(&dhx, hx.size() * sizeof(uint16_t));
        cudaMalloc(&dhy, hy.size() * sizeof(uint16_t));
        cudaMalloc(&dho, ho.size() * sizeof(float));
        cudaMemcpy(dhx, hx.data(), hx.size() * sizeof(uint16_t), cudaMemcpyHostToDevice);
        cudaMemcpy(dhy, hy.data(), hy.size() * sizeof(uint16_t), cudaMemcpyHostToDevice);
        cudaMemcpy(dho, y.data(), rows * dout * sizeof(float), cudaMemcpyHostToDevice);
        selfedit_v2::factored_kernel<<<rows, selfedit_v2::kThreads>>>(dhx, dl, dr, dg, dt, dmeta,
                                                                     dho, din, din, dout, flag);
        err = cudaDeviceSynchronize();
        if (err != cudaSuccess) { printf("CUDA error fp16: %s\n", cudaGetErrorString(err)); return 4; }
        cudaMemcpy(ho.data(), dho, ho.size() * sizeof(float), cudaMemcpyDeviceToHost);
        FILE* h = fopen("harness_out_fp16.bin", "wb");
        fwrite(ho.data(), sizeof(float), ho.size(), h);
        fclose(h);
        printf("fp16 ok\n");
    }
    printf("ok flag=%d\n", host_flag);
    return 0;
}
"""


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    text = SRC.read_text(encoding="utf-8")
    tu = STUBS + extract_namespace(text) + RUNNER
    (WORK / "harness.cu").write_text(tu, encoding="ascii")

    rank = int(os.environ.get("KH_RANK", "2"))
    mode = MODES[int(os.environ.get("KH_MODE", "1"))]
    preserve = int(os.environ.get("KH_PRESERVE", "1"))
    din, dout, rows = 130, 66, 3
    rng = np.random.default_rng(7)
    x = rng.normal(size=(rows, din))
    y = rng.normal(size=(rows, dout))
    left = rng.normal(size=(rank, dout)) * 0.1
    right = rng.normal(size=(rank, din)) * 0.1
    gate = rng.normal(size=(rank, din))
    gate /= np.linalg.norm(gate, axis=1, keepdims=True)
    tau = np.full(rank, 0.05) if mode == "step" else np.linspace(-0.2, 0.4, rank)
    if os.environ.get("KH_ZERO_X"):
        x[:] = 0.0
    if os.environ.get("KH_ZERO_Y"):
        y[:] = 0.0
    if os.environ.get("KH_CLOSED_TAU"):
        tau[:] = 1.0

    blob = b"".join(struct.pack("<%df" % a.size, *a.ravel()) for a in (x, y))
    blob += struct.pack("<i", rank)
    blob += b"".join(struct.pack("<%df" % a.size, *a.ravel()) for a in (left, right, gate, tau))
    blob += struct.pack("<2i", int(os.environ.get("KH_MODE", "1")), preserve)
    (WORK / "harness_in.bin").write_bytes(blob)

    bat = r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
    cmd = f'call "{bat}" >nul && nvcc -O2 -arch=sm_70 "{WORK}/harness.cu" -o "{WORK}/harness.exe"'
    build = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    result = {"compile_rc": build.returncode, "rank": rank, "mode": mode, "preserve_norm": bool(preserve)}
    if build.returncode != 0:
        result["stderr_tail"] = (build.stderr or "")[-300:]
        print(json.dumps(result))
        return
    run = subprocess.run([str(WORK / "harness.exe")], capture_output=True, text=True, cwd=str(WORK))
    result["run"] = run.stdout.strip()
    if run.returncode != 0:
        print(json.dumps(result))
        return

    import gated_math_reference as ref
    proposal = {"lefts": left.tolist(), "rights": right.tolist(), "gate": gate.tolist(),
                "thresholds": tau.tolist(), "rank": rank, "gate_mode": mode, "preserve_norm": bool(preserve)}
    expected = ref.apply_reference(x, y, proposal)
    got = np.fromfile(WORK / "harness_out.bin", dtype="<f4").reshape(rows, dout)
    diff = np.abs(got - expected)
    scale = max(float(np.abs(expected).max()), 1e-12)
    result["parity"] = {"max_abs": float(diff.max()), "max_rel": float(diff.max() / scale),
                        "closed_gate_bitwise": bool(np.array_equal(got, y)) if mode != "always" else None}
    fp16_path = WORK / "harness_out_fp16.bin"
    if os.environ.get("KH_FP16") and fp16_path.is_file():
        got16 = np.fromfile(fp16_path, dtype="<f4").reshape(rows, dout)
        # Compare against the oracle fed with the same fp16-quantised inputs, as the spec requires.
        expected16 = ref.apply_reference(x.astype("<f2").astype(np.float32), y, proposal)
        diff16 = np.abs(got16 - expected16)
        result["parity_fp16"] = {"max_abs": float(diff16.max()), "max_rel": float(diff16.max() / scale)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()