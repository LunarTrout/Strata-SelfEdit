"""Count archived verdicts per case and size the sample needed to notice a fall from the observed rate.

Why this exists. Earlier power numbers assumed a base rate; using each case's own recorded passes gives an honest
threshold instead of a round guess.

Usage:  python tools/surface-verdict-basis.py CASE [CASE ...]
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict

from pathlib import Path
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
PASSED = ("pass", "win", "tie")


def main() -> int:
    wanted = sys.argv[1:] or ["regression-2048-move-ws"]
    counts: dict[str, Counter] = defaultdict(Counter)
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            verdict = entry.get("verdict")
            # Invalid and error verdicts come from ceiling cuts and grader failures rather than from the model,
            # so they are counted separately instead of being folded into failures.
            if verdict in PASSED:
                counts[str(entry.get("case"))]["passed"] += 1
            elif verdict in ("invalid", "error"):
                counts[str(entry.get("case"))]["unusable"] += 1
            elif verdict:
                counts[str(entry.get("case"))]["failed"] += 1

    z_alpha = stats.norm.ppf(0.975)
    z_beta = stats.norm.ppf(0.8)
    for case_id in wanted:
        passed, failed = counts[case_id]["passed"], counts[case_id]["failed"]
        unusable = counts[case_id]["unusable"]
        total = passed + failed
        if not total:
            print(f"{case_id}: no verdicts recorded")
            continue
        base = passed / total
        print(f"{case_id}: {passed} passed of {total} usable (excluded {unusable}) -> rate {base:.2f}")
        for drop in (0.2, 0.3):
            other = max(0.0, base - drop)
            pooled = (base + other) / 2
            per_arm = ((z_alpha * (2 * pooled * (1 - pooled)) ** 0.5 +
                        z_beta * (base * (1 - base) + other * (1 - other)) ** 0.5) ** 2) / (base - other) ** 2
            print(f"   drop {drop:.1f} -> {per_arm:.0f} pairs per arm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
