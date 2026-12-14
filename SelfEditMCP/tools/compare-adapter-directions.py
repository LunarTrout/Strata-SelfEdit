"""Compare stored unit directions so dose claims about sign and magnitude can be checked numerically.

Usage:  python tools/compare-adapter-directions.py ID_A ID_B
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(adapter_id: str) -> dict:
    return json.loads((ROOT / "adapters" / f"{adapter_id}.json").read_text(encoding="utf-8"))


def main() -> int:
    left, right = load(sys.argv[1]), load(sys.argv[2])
    # unit_direction is stored as [index, value] pairs; compare the values by position.
    a = [pair[1] for pair in (left.get("unit_direction") or [])]
    b = [pair[1] for pair in (right.get("unit_direction") or [])]
    if not a or not b or len(a) != len(b):
        print(f"directions missing or different lengths: {len(a)} vs {len(b)}")
        return 1
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    cos = dot / (norm_a * norm_b) if norm_a and norm_b else 0.0
    print(f"{sys.argv[1][:8]} alpha={left.get('alpha')} tensor={left.get('tensor')}")
    print(f"{sys.argv[2][:8]} alpha={right.get('alpha')} tensor={right.get('tensor')}")
    print(f"cosine between unit directions: {cos:.6f}  (norms {norm_a:.4f}, {norm_b:.4f})")
    print(f"effective signed magnitude product: {left.get('alpha', 0) * right.get('alpha', 0) * cos:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
