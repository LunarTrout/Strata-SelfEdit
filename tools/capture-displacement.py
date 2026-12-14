"""Measure how far a captured activation sits from its pre-edit value and how that aligns with adapter directions.

Usage:  python tools/capture-displacement.py CAPTURE_DIR ADAPTER_JSON...
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def load_vector(path: Path) -> np.ndarray:
    raw = path.read_bytes()
    return np.frombuffer(raw, dtype=np.float32)


def unit_of(adapter: dict) -> np.ndarray:
    pairs = sorted(adapter["unit_direction"], key=lambda item: item[0])
    vector = np.zeros(len(pairs), dtype=np.float32)
    for index, value in pairs:
        vector[index] = value
    norm = float(np.linalg.norm(vector))
    return vector / norm if norm else vector


def main() -> int:
    directory = ROOT / sys.argv[1] if not Path(sys.argv[1]).is_absolute() else Path(sys.argv[1])
    before = load_vector(directory / "decode.before.f32")
    after = load_vector(directory / "decode.input.f32")
    print(f"before width {before.size} norm {np.linalg.norm(before):.4f} | input width {after.size} norm {np.linalg.norm(after):.4f}")
    if before.size == after.size:
        delta = after - before
        print(f"displacement norm {np.linalg.norm(delta):.4f} | relative {np.linalg.norm(delta) / max(np.linalg.norm(before), 1e-9):.4f}")
    else:
        print("widths differ: snapshots are different tensors, no displacement computed")
    for spec in sys.argv[2:]:
        adapter = json.loads((ROOT / "adapters" / spec).read_text(encoding="utf-8"))
        direction = unit_of(adapter)
        if direction.size != before.size:
            print(f"{spec[:8]} width mismatch {direction.size}")
            continue
        for label, vector in (("before", before), ("input", after)):
            if direction.size != vector.size:
                continue
            norm = float(np.linalg.norm(vector))
            proj = float(np.dot(direction, vector)) / max(norm, 1e-9)
            relative = abs(adapter["alpha"]) * abs(proj) / max(norm, 1e-9)
            print(f"{spec[:8]} alpha {adapter['alpha']:>5} vs {label:<6} normalized projection {proj:>8.4f} "
                  f"estimated relative shift {relative:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
