"""Check whether reported reasoning tokens vary at all, per case, across non-cached legs.

Why this exists. Every boolean_expressions-0 leg seen so far reports exactly 6 161 reasoning tokens while its
completion varies by hundreds, and the same constant appeared under different adapters. Either thinking really
is pinned — which would make 'reasoning share' comparisons meaningless — or the field is reported at a coarse
granularity. This prints, per case, how many distinct reasoning values occur against how many readings, which
distinguishes the two without spending an episode.

Usage:  python tools/reasoning-constancy.py [--min N]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    minimum = 3
    if "--min" in sys.argv:
        minimum = int(sys.argv[sys.argv.index("--min") + 1])

    data = {}
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            leg = entry.get("base")
            if not leg or leg.get("cached"):
                continue
            usage = leg.get("usage") or {}
            completion = int(usage.get("completion_tokens") or 0)
            reasoning = int((usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0)
            if not completion:
                continue
            data.setdefault(str(entry.get("case")), []).append((completion, reasoning))

    print(f"{'case':<24} {'n':>3} {'distinct reasoning':>18} {'distinct completion':>19} {'constant?':>10}")
    print("-" * 78)
    for case in sorted(data):
        samples = data[case]
        if len(samples) < minimum:
            continue
        reasons = {r for _, r in samples}
        comps = {c for c, _ in samples}
        constant = "YES" if len(reasons) == 1 else ""
        print(f"{case:<24} {len(samples):>3} {len(reasons):>18} {len(comps):>19} {constant:>10}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
