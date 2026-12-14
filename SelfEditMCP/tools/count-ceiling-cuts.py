"""Count legs per case that ended at their ceiling, to size future ceilings against observed cost.

Why this exists. Several invalid verdicts came from runs cut near their limit; knowing which cases hit walls and how
often keeps comparisons from silently measuring truncation.

Usage:  python tools/count-ceiling-cuts.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    per_case: dict[str, Counter] = defaultdict(Counter)
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        plans = {item.get("case"): item.get("max_tokens")
                 for item in ((result.get("summary") or {}).get("validation") or {}).get("plan") or []}
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            case_id = str(entry.get("case"))
            leg = entry.get("base") or entry.get("candidate") or {}
            usage = leg.get("usage") or {}
            completion = int(usage.get("completion_tokens") or 0)
            ceiling = plans.get(case_id)
            if not completion:
                continue
            per_case[case_id]["legs"] += 1
            if ceiling and completion >= ceiling - 64:
                per_case[case_id]["at_ceiling"] += 1
            if entry.get("verdict") == "invalid":
                per_case[case_id]["invalid"] += 1

    print(f"{'case':<26}{'legs':>6}{'at_ceiling':>12}{'invalid':>9}")
    for case_id in sorted(per_case, key=lambda name: -(per_case[name]['at_ceiling'])):
        counts = per_case[case_id]
        print(f"{case_id:<26}{counts['legs']:>6}{counts['at_ceiling']:>12}{counts['invalid']:>9}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
