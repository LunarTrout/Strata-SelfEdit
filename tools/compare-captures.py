"""Compare snapshot vectors from two captures to see whether edits scale their effect.

Usage:  python tools/compare-captures.py DIR_A DIR_B
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def load(directory: Path, name: str) -> np.ndarray:
    return np.frombuffer((directory / name).read_bytes(), dtype=np.float32)


def main() -> int:
    first = ROOT / sys.argv[1] if not Path(sys.argv[1]).is_absolute() else Path(sys.argv[1])
    second = ROOT / sys.argv[2] if not Path(sys.argv[2]).is_absolute() else Path(sys.argv[2])
    for name in ("decode.before.f32", "decode.input.f32"):
        left = load(first, name)
        right = load(second, name)
        delta = right - left
        norm = float(np.linalg.norm(left))
        print(f"{name:<20} widths {left.size}/{right.size} | max abs diff {np.abs(delta).max():.5f} "
              f"| relative {np.linalg.norm(delta) / max(norm, 1e-9):.5f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
