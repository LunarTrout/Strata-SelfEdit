"""Count passing legs whose grader reported no evidence, per case and per checkpoint era.

Why this exists. dna-assembly's passes carried passed=true with an empty detail while the workspace surface's carry
'OK'. Measuring how widespread empty details are says how much of the archived pass record can be quoted.

Usage:  python tools/count-vacuous-passes.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    # Counters, not plain dicts: incrementing a missing key raised KeyError on the first case.
    per_case: dict[str, Counter] = defaultdict(Counter)
    era_totals: Counter = Counter()
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        runtime = str(((result.get("summary") or {}).get("identity") or {}).get("trial_runtime") or "?")[:8]
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            verdict = entry.get("verdict")
            if verdict not in ("pass", "win", "tie"):
                continue
            graders = entry.get("base_graders") or entry.get("candidate_graders") or entry.get("graders") or []
            empty = bool(graders) and all(not str(item.get("detail") or "").strip() for item in graders)
            case_id = str(entry.get("case"))
            per_case[case_id]["total"] += 1
            per_case[case_id]["vacuous" if empty else "evidenced"] += 1
            era_totals[(runtime, "vacuous" if empty else "evidenced")] += 1

    print(f"{'case':<26}{'total':>7}{'vacuous':>9}{'evidenced':>11}")
    for case_id in sorted(per_case, key=lambda name: -per_case[name]["vacuous"]):
        counts = per_case[case_id]
        print(f"{case_id:<26}{counts['total']:>7}{counts['vacuous']:>9}{counts['evidenced']:>11}")
    print("\nby checkpoint era:", dict(era_totals))
    return 0


if __name__ == "__main__":
    sys.exit(main())
