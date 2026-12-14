"""Compare two all-layer scans on their shared layers using the captured pre-edit vectors.

Why this exists. The bundled comparison requires identical coverage, and the scans landed with different target
counts; working on the intersection keeps the measurement usable without rerunning anything.

Usage:  python tools/scan-compare-intersection.py RUN_A RUN_B
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def collect(run: str) -> dict[int, tuple[str, list[Path]]]:
    report = json.loads((ROOT / "trials" / "projection" / run / "output" / "result.json").read_text(encoding="utf-8"))
    circuit = report["circuit"]
    out: dict[int, tuple[str, list[Path]]] = {}
    for label, target in circuit["targets"].items():
        operation, layer = target[0], target[1]
        paths = [ROOT / "trials" / "projection" / run / "output" / f"{arm}.{label}.before.f32" for arm in circuit["arms"]]
        if all(p.exists() for p in paths):
            out[layer] = (operation, paths)
    return out


def main() -> int:
    left = collect(sys.argv[1])
    right = collect(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
    shared = sorted(set(left) & set(right))
    print(f"layers A {len(left)} B {len(right)} shared {len(shared)}")
    if not shared:
        for run in ([sys.argv[1], sys.argv[2]] if len(sys.argv) > 2 else [sys.argv[1]]):
            alone = collect(run)
            rows = []
            for layer, (operation, paths) in alone.items():
                vectors = np.stack([np.fromfile(p, dtype="<f4") for p in paths]).astype(float)
                noise = float(np.linalg.norm(vectors - vectors.mean(axis=0), axis=1).max())
                scale = max(float(np.linalg.norm(vectors.mean(axis=0))), 1e-12)
                rows.append((layer, operation, noise / scale))
            rows.sort(key=lambda item: item[2])
            print(f"run {run[:8]} quietest layers (relative noise)")
            for layer, operation, ratio in rows[:8]:
                print(f"  layer {layer:>3} {operation:<12} {ratio:.4f}")
        return 0
    rows = []
    for layer in shared:
        op_a, paths_a = left[layer]
        op_b, paths_b = right[layer]
        if op_a != op_b:
            continue
        vectors = np.stack([np.fromfile(p, dtype="<f4") for p in paths_a]).astype(float)
        noise = float(np.linalg.norm(vectors - vectors.mean(axis=0), axis=1).max())
        scale = max(float(np.linalg.norm(vectors.mean(axis=0))), 1e-12)
        rows.append((layer, op_a, noise / scale))
    rows.sort(key=lambda item: -item[2])
    for layer, operation, ratio in rows[:12]:
        print(f"layer {layer:>3} {operation:<12} relative noise {ratio:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
