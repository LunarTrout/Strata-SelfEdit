"""Compare a fitted rank one direction with previously used hand directions by cosine and scale.

Why this exists. Before spending engine time on screening it is worth knowing whether a fitted factor repeats an old
handmade direction or points somewhere new.

Usage:  python tools/compare-fit-hand.py --proposal A.json [--proposal B.json] --adapters ID1,ID2
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def dense(reference) -> dict:
    pairs = reference.get("unit_direction") or []
    return {int(index): float(value) for index, value in pairs}


def cosine(left: dict, right: dict) -> float:
    keys = set(left) | set(right)
    dot = sum(left.get(key, 0.0) * right.get(key, 0.0) for key in keys)
    norm_left = math.sqrt(sum(value * value for value in left.values()))
    norm_right = math.sqrt(sum(value * value for value in right.values()))
    if not norm_left or not norm_right:
        return 0.0
    return dot / (norm_left * norm_right)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proposal", action="append", required=True)
    parser.add_argument("--adapters", required=True)
    options = parser.parse_args()

    proposals = []
    for path in options.proposal:
        data = json.loads((ROOT / path).read_text(encoding="utf-8"))
        vector = dense({"unit_direction": [[index, value] for index, value in enumerate(data["right"])]})
        proposals.append((Path(path).name, data.get("tensor"), vector))
    for adapter_id in [item.strip() for item in options.adapters.split(",") if item.strip()]:
        path = ROOT / "adapters" / f"{adapter_id}.json"
        if not path.exists():
            print(f"{adapter_id}: adapter file absent")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        vector = dense(data)
        for name, tensor, other in proposals:
            print(f"{adapter_id} ({data.get('tensor')}, alpha {data.get('alpha')}) vs {name} ({tensor}): cosine {cosine(vector, other):+.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
