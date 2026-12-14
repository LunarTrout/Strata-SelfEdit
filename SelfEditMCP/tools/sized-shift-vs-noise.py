"""Estimate how large a packed rank one shift is compared with the observed spread of real states.

Why this exists. Screening only detects a factor if its induced change exceeds measurement noise, so the ratio is
computed from saved snapshots before spending engine time.

Usage:  python tools/sized-shift-vs-noise.py --proposal P.json --states A.before.f32 B.before.f32 [--scale 1]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read_floats(path: Path) -> list[float]:
    """Snapshots are raw float32 buffers, so they are read as bytes rather than text."""
    import numpy as np

    values = np.fromfile(path, dtype=np.float32)
    if values.size:
        return [float(value) for value in values.tolist()]
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proposal", required=True)
    parser.add_argument("--states", nargs="+", required=True)
    parser.add_argument("--scale", type=float, default=1.0)
    options = parser.parse_args()

    proposal = json.loads((ROOT / options.proposal).read_text(encoding="utf-8"))
    right = [float(value) for value in proposal["right"]]
    left = [float(value) for value in proposal["left"]]
    right_norm = math.sqrt(sum(value * value for value in right))
    left_norm = math.sqrt(sum(value * value for value in left))

    norms = []
    for reference in options.states:
        values = read_floats(ROOT / reference)
        norms.append(math.sqrt(sum(value * value for value in values)))
    spread = max(norms) - min(norms) if len(norms) > 1 else 0.0
    typical = sum(norms) / len(norms) if norms else 0.0
    shift = options.scale * right_norm * typical
    print(f"right norm {right_norm:.4f} left norm {left_norm:.4f} typical state norm {typical:.2f}")
    print(f"predicted shift about {shift:.2f}; observed spread across states {spread:.2f}")
    print(f"ratio shift over spread {shift / spread:.4f}" if spread else "single state: no spread available")
    return 0


if __name__ == "__main__":
    sys.exit(main())
