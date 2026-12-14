"""Count passing legs from the current checkpoint that are neither cached nor evidence-free.

Why this exists. Survivor tallies mixed eras and included cached legs; this narrows to what today's model file can
actually support, split by whether the grader printed anything.

Usage:  python tools/count-current-era-passes.py RUNTIME_PREFIX
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    wanted = (sys.argv[1] if len(sys.argv) > 1 else "382dc046")
    per_case: dict[str, Counter] = defaultdict(Counter)
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        runtime = str(((result.get("summary") or {}).get("identity") or {}).get("trial_runtime") or "")
        if not runtime.startswith(wanted):
            continue
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            if entry.get("verdict") not in ("pass", "win", "tie"):
                continue
            leg = entry.get("base") or entry.get("candidate") or {}
            if leg.get("cached"):
                per_case[str(entry.get("case"))]["cached"] += 1
                continue
            graders = (entry.get("base_graders") or entry.get("candidate_graders")
                       or entry.get("graders") or [])
            empty = bool(graders) and all(not str(item.get("detail") or "").strip() for item in graders)
            per_case[str(entry.get("case"))]["vacuous" if empty else "quotable"] += 1

    quotable = {case: counts["quotable"] for case, counts in per_case.items() if counts["quotable"]}
    print(f"runtime prefix {wanted}")
    print(f"{'case':<26}{'quotable':>9}{'vacuous':>9}{'cached':>8}")
    for case in sorted(per_case):
        counts = per_case[case]
        print(f"{case:<26}{counts['quotable']:>9}{counts['vacuous']:>9}{counts['cached']:>8}")
    print(f"\ncases with quotable passes: {len(quotable)}; legs: {sum(quotable.values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
