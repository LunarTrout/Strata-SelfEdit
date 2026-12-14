"""Rank layers by how much the failing and passing branch states differ, relative to their own size.

Why this exists. Site choice should follow measured divergence along the real trajectory, not a guess about depth.

Usage:  python tools/rank-layers-by-branch-difference.py RUN_FAIL RUN_PASS [--layers 0,1,2]
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fail_run")
    parser.add_argument("pass_run")
    parser.add_argument("--layers", default=",".join(str(index) for index in range(40)))
    options = parser.parse_args()

    folders = [ROOT / "trials" / "projection" / run / "output" for run in (options.fail_run, options.pass_run)]
    rows = []
    for layer in [int(value) for value in options.layers.split(",") if value.strip()]:
        name = f"base.L{layer}.before.f32"
        vectors = []
        for folder in folders:
            path = folder / name
            if not path.exists():
                break
            vectors.append(np.fromfile(path, dtype=np.float32))
        if len(vectors) != 2:
            continue
        left, right = vectors
        difference = float(np.linalg.norm(right - left))
        typical = 0.5 * (float(np.linalg.norm(left)) + float(np.linalg.norm(right)))
        cosine = float(np.dot(left, right) / (np.linalg.norm(left) * np.linalg.norm(right)))
        rows.append((difference / typical, layer, difference, typical, cosine))
    rows.sort(reverse=True)
    for ratio, layer, difference, typical, cosine in rows[:12]:
        print(f"layer {layer:>2} relative difference {ratio:.4f} norm_delta {difference:.3f} typical {typical:.2f} cosine {cosine:+.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
