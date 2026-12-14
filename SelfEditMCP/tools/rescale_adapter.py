"""Rescale an existing rank-1 adapter to a new alpha, as a new adapter file.

Why: an adapter's strength is alpha*sign * unit_direction, and the unit direction's own norm is
whatever the contrast happened to produce.  A prompt-style contrast yields a tiny unit norm
(~0.07) while the layer's prefill mean row is ~4.8, so alpha=1 moves the state by 1.5% -- below
measurement threshold.  The meaningful knob is the *relative* shift ||alpha*d|| / ||h||, so this
tool rewrites alpha to hit a target ratio given the measured row norm.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import server  # noqa: E402  (needs ROOT on sys.path)

ADAPTERS = ROOT / "adapters"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--alphas", default="8,20")
    args = ap.parse_args()

    src = json.loads((ADAPTERS / f"{args.adapter}.json").read_text(encoding="utf-8"))
    src.pop("adapter_id", None)
    for value in [float(v) for v in args.alphas.split(",") if v.strip()]:
        out = dict(src)
        out["alpha"] = value
        out["parent"] = args.adapter
        out["hypothesis"] = f"{src.get('hypothesis', '')} | rescaled alpha={value} from {args.adapter}"
        key = server.record("adapters", out)
        print(f"  alpha={value:<6} {key}  (from {args.adapter})")


if __name__ == "__main__":
    main()
