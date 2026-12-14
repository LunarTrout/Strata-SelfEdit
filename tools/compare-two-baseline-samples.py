"""Compare two unedited reading sets of one case to obtain the noise floor between independent samples.

Usage:  python tools/compare-two-baseline-samples.py TRIAL_A TRIAL_B [CASE]
"""

from __future__ import annotations

import json
import sys
from statistics import mean, pstdev
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def legs(trial_id: str) -> list[int]:
    result = json.loads((ROOT / "trials" / trial_id / "result.json").read_text(encoding="utf-8"))
    values = []
    for entry in result.get("baseline") or []:
        leg = entry.get("base") or entry.get("candidate") or {}
        completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
        if completion:
            values.append(completion)
    return values


def main() -> int:
    ids = sys.argv[1:3]
    a, b = legs(ids[0]), legs(ids[1])
    print(f"{ids[0][:8]}: n={len(a)} values {sorted(a)} mean {mean(a):.0f} sd {pstdev(a):.0f}")
    print(f"{ids[1][:8]}: n={len(b)} values {sorted(b)} mean {mean(b):.0f} sd {pstdev(b):.0f}")
    if len(a) > 1 and len(b) > 1:
        pooled = ((pstdev(a) ** 2 + pstdev(b) ** 2) / 2) ** 0.5
        se = pooled * (2 ** 0.5) / len(a) ** 0.5
        diff = mean(b) - mean(a)
        print(f"sample difference {diff:.0f} tokens; paired standard error ~{se:.0f}; ratio {abs(diff) / se:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
