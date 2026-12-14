"""Size how many pairs word_sorting-0 needs to resolve token effects, given its tight reasoning spread.

Why this exists. Its standard deviation is around 128 tokens against seven thousand elsewhere, so token comparisons
here may be feasible where they are not on the workspace surface.

Usage:  python tools/sorting-token-power.py CASE [--deltas 50,100,200]
"""

from __future__ import annotations

import json
import sys
from statistics import pstdev
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def readings(case_id: str) -> list[int]:
    values = []
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            if entry.get("case") != case_id:
                continue
            leg = entry.get("base") or entry.get("candidate") or {}
            if leg.get("cached"):
                continue
            completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
            if completion:
                values.append(completion)
    return values


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    case_id = args[0] if args else "word_sorting-0"
    deltas = [100.0]
    if "--deltas" in sys.argv:
        deltas = [float(x) for x in sys.argv[sys.argv.index("--deltas") + 1].split(",")]

    values = readings(case_id)
    sd = pstdev(values)
    pair_sd = sd * (2 ** 0.5)
    print(f"{case_id}: n={len(values)} completion sd={sd:.0f} -> pair sd={pair_sd:.0f}")
    for delta in deltas:
        for sigma in (1.96, 2.8):
            pairs = (sigma * pair_sd / delta) ** 2
            print(f"   delta {delta:>5.0f} tokens at {sigma:.2f} sigma: {pairs:.1f} pairs per arm "
                  f"({pairs * 15 / 60:.1f} min if each reading takes 15 s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
