"""Report completion and reasoning-share distributions per case for both model files, cached legs excluded.

Why this exists. The overthinking claim is about reasoning tokens, and every case that has readings under both
serves can speak to it without spending an episode. Cached legs are excluded because they re-report one
trajectory: that filter cut word_sorting-0 from four passes to two earlier and is why counts here mean runs.

Reads trials/*/result.json directly (baseline and pairs entries), groups by identity.trial_runtime prefix so
old (a3026f1d) and new (382dc046) never mix, and prints n, mean completion, mean reasoning share and range.

Usage:  python tools/checkpoint-shift.py [--min N]
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GROUPS = {"a3026f1d": "old Q4_K", "382dc046": "new IQ3"}


def main() -> int:
    minimum = 2
    if "--min" in sys.argv:
        minimum = int(sys.argv[sys.argv.index("--min") + 1])

    data = {}
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        runtime = str(((result.get("summary") or {}).get("identity") or {}).get("trial_runtime") or "")[:8]
        if runtime not in GROUPS:
            continue
        plan = {p.get("case"): p for p in ((result.get("validation") or {}).get("plan") or [])}
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            case_key = str(entry.get("case"))
            leg = entry.get("base")
            if not leg or leg.get("cached"):
                continue
            usage = leg.get("usage") or {}
            completion = int(usage.get("completion_tokens") or 0)
            reasoning = int((usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0)
            if not completion:
                continue
            # Grouping by ceiling as well: comparing a 500-token wall probe against an 8 192 run measures where
            # truncation lands, which is how web_of_lies-0 appeared nine times cheaper under the old file.
            ceiling = int((plan.get(case_key) or {}).get("max_tokens")
                          or (entry.get("params") or {}).get("max_tokens") or 0)
            data.setdefault((case_key, runtime, ceiling), []).append((completion, reasoning))

    cases = sorted({key[0] for key in data})
    ceilings = sorted({key[2] for key in data})
    print(f"{'case':<24} {'ceiling':>8} {'serve':<10} {'n':>3} {'mean c':>8} {'sd c':>6} {'range':>6} {'reason%':>8}")
    print("-" * 78)
    comparable = 0
    for case in cases:
        for ceiling in ceilings:
            old = data.get((case, "a3026f1d", ceiling)) or []
            new = data.get((case, "382dc046", ceiling)) or []
            if len(old) >= minimum and len(new) >= minimum:
                comparable += 1
            for runtime, samples in (("a3026f1d", old), ("382dc046", new)):
                if len(samples) < minimum:
                    continue
                completions = [c for c, _ in samples]
                shares = [r / c for c, r in samples if c]
                sd = round(statistics.stdev(completions)) if len(completions) > 1 else "-"
                print(f"{case:<24} {ceiling:>8} {GROUPS[runtime]:<10} {len(samples):>3} "
                      f"{statistics.mean(completions):>8.0f} {str(sd):>6} "
                      f"{max(completions)-min(completions):>6} {100*statistics.mean(shares):>7.1f}%")
    print()
    print(f"case-ceiling pairs with BOTH serves at n>={minimum}: {comparable}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
