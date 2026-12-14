"""Report the spread of reasoning tokens per case so noise scales can be quoted as quartiles, not just counts.

Why this exists. Boolean pins its thinking while sorting and the workspace surface vary; knowing their interquartile
ranges says how much movement a pair would need to look real.

Usage:  python tools/reasoning-spread.py CASE [CASE ...]
"""

from __future__ import annotations

import json
import sys
from statistics import mean, pstdev
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    cases = sys.argv[1:] or ["word_sorting-0", "regression-2048-move-ws"]
    for case_id in cases:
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
                reasoning = int((leg.get("usage") or {}).get("completion_tokens_details", {}).get("reasoning_tokens") or 0)
                if reasoning:
                    values.append(reasoning)
        if len(values) < 3:
            print(f"{case_id}: only {len(values)} readings")
            continue
        ordered = sorted(values)
        q1, median, q3 = ordered[len(ordered) // 4], ordered[len(ordered) // 2], ordered[3 * len(ordered) // 4]
        print(f"{case_id}: n={len(values)} distinct={len(set(values))} mean={mean(values):.0f} sd={pstdev(values):.0f}")
        print(f"   quartiles {q1} / {median} / {q3}; range {ordered[0]}..{ordered[-1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
