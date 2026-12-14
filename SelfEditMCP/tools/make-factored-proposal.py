"""Build a factored rank-one proposal from a captured input vector and an adapter direction.

Why this exists. Factored slots accept left and right factors per layer, so testing another site needs a proposal
file assembled from measured vectors rather than hand typed values.

Usage:  python tools/make-factored-proposal.py CAPTURE_DIR ADAPTER_JSON --output NAME.json [--scale 1.0]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture_dir")
    parser.add_argument("adapter")
    parser.add_argument("--output", required=True)
    parser.add_argument("--scale", type=float, default=1.0)
    options = parser.parse_args()

    capture = ROOT / options.capture_dir if not Path(options.capture_dir).is_absolute() else Path(options.capture_dir)
    adapter = json.loads((ROOT / "adapters" / options.adapter).read_text(encoding="utf-8"))
    right = np.frombuffer((capture / "decode.input.f32").read_bytes(), dtype=np.float32)

    pairs = sorted(adapter["unit_direction"], key=lambda item: item[0])
    left = np.zeros(len(pairs), dtype=np.float32)
    for index, value in pairs:
        left[index] = value
    norm = float(np.linalg.norm(left))
    if norm:
        left = left / norm
    left *= options.scale

    payload = {"rank": 1, "left": [float(v) for v in left], "right": [float(v) for v in right]}
    out = ROOT / "trials" / "projection" / options.output
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload), encoding="utf-8")
    print(f"wrote {out}: left {len(left)} right {len(right)} scale {options.scale}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
