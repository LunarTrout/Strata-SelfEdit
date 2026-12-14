"""Compare captured per layer states of two legs on the new short fork.

Why this exists. Relative displacement per layer is needed to pick candidate sites for a fresh mechanism.

Usage:  python tools/compare-new-fork-layers.py <fail_run> <pass_run>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def load(run: str, layer: int) -> np.ndarray | None:
    path = ROOT / "trials" / "projection" / run / "output" / f"base.L{layer}.before.f32"
    if not path.exists():
        return None
    return np.fromfile(path, dtype="<f4").astype(np.float64)


def main() -> int:
    fail_run, pass_run = sys.argv[1], sys.argv[2]
    rows = []
    for layer in range(40):
        left = load(fail_run, layer)
        right = load(pass_run, layer)
        if left is None or right is None:
            continue
        scale = (np.linalg.norm(left) + np.linalg.norm(right)) / 2.0
        relative = float(np.linalg.norm(left - right) / scale) if scale else None
        cosine = float(np.dot(left, right) / scale**2) if scale else None
        rows.append((layer, relative, cosine))
    ranked = sorted(rows, key=lambda item: -(item[1] or 0.0))
    print(json.dumps({"layers_compared": len(rows), "top": ranked[:8]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
