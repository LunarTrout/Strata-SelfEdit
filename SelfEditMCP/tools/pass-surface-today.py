"""List which cases actually pass on the CURRENT checkpoint, using fresh legs only.

Why this exists. Re-grading under the fixed grader destroyed two thirds of the exposed passes, and fresh runs
confirmed only some of the survivors. The session's inventory therefore needs an era attached: verdicts
recorded before _grader_argv mostly fail now, and cached legs disagree with fresh ones (word_sorting-1 flipped
three times, web_of_lies-0 swung from 1 770 to 4 215 completion). This tool reports, per case, how many of its
observations were generated on the current trial_runtime and how those graded.

Freshness is read from each trial's identity.trial_runtime rather than assumed, so a case is credited only for
legs produced by the serve that is running now.

Usage:  python tools/pass-surface-today.py [--runtime PREFIX]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    prefix = "382dc046"
    if "--runtime" in sys.argv:
        prefix = sys.argv[sys.argv.index("--runtime") + 1]

    rows = {}
    skipped_cached = 0
    duplicates = 0
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        runtime = str(((result.get("summary") or {}).get("identity") or {}).get("trial_runtime") or "")
        if not runtime.startswith(prefix):
            continue
        entries = list(result.get("baseline") or []) + list(result.get("pairs") or [])
        for entry in entries:
            case = str(entry.get("case") or "")
            usage = (entry.get("base") or {}).get("usage") or {}
            completion = int(usage.get("completion_tokens") or 0)
            cached = bool((entry.get("base") or {}).get("cached"))
            # A cached leg is the SAME observation re-reported, not a new trial of the case: boolean showed
            # 6 749 twice and word_sorting-0 805 twice, which inflated their pass counts. Counting only freshly
            # generated legs makes 'five passes' mean five runs.
            if cached:
                skipped_cached += 1
                continue
            verdict = str(entry.get("verdict") or "?")
            # Effective n counts DISTINCT token readings: four cases showed five trials carrying one identical
            # (completion, reasoning) pair, so trial counts overstate how many observations exist.
            key = (int(completion), int(((entry.get("base") or {}).get("usage") or {})
                   .get("completion_tokens_details", {}).get("reasoning_tokens") or 0))
            seen = rows.setdefault(case, [0, 0, []])[2]
            if key in {sample[0] for sample in seen}:
                duplicates += 1
                continue                        # same token reading re-reported by another trial
            # A base leg's own outcome is what matters; 'win'/'loss' describe the pair.
            if verdict in ("pass", "fail"):
                pass_count = rows.setdefault(case, [0, 0, []])[0]
                fail_count = rows[case][1]
                if verdict == "pass":
                    rows[case][0] = pass_count + 1
                else:
                    rows[case][1] = fail_count + 1
                rows[case][2].append((key, result_path.parent.name[:8]))

    print(f"cached legs excluded: {skipped_cached}   duplicate readings dropped: {duplicates}")
    print(f"{'case':<26} {'pass':>5} {'fail':>5}   distinct token readings")
    print("-" * 74)
    for case in sorted(rows):
        passes, fails, samples = rows[case]
        tokens = ", ".join(str(sample[0][0]) for sample in sorted(samples))
        marker = "  <- stable-looking" if fails == 0 and passes >= 2 else ""
        print(f"{case:<26} {passes:>5} {fails:>5}   {tokens[:38]}{marker}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
