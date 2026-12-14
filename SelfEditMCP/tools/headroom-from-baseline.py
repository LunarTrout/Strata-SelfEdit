"""Report pass counts and completion lengths per case from a baseline-only run.

Usage:  python tools/headroom-from-baseline.py TRIAL_ID
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    trial = sys.argv[1] if len(sys.argv) > 1 else "eaeb251ba114dc7e7dc178e6"
    data = json.loads((ROOT / "trials" / f"{trial}" / "result.json").read_text(encoding="utf-8"))
    per_case: dict[str, list[int]] = defaultdict(list)
    passes: dict[str, int] = defaultdict(int)
    for leg in data.get("baseline") or []:
        case_id = leg.get("case", "?").split("-copy-")[0]
        verdict = leg.get("verdict")
        usage = ((leg.get("base") or {}).get("usage") or {})
        completion = usage.get("completion_tokens") or 0
        per_case[case_id].append(completion)
        if verdict == "pass":
            passes[case_id] += 1
    for case_id, lengths in sorted(per_case.items()):
        print(f"{case_id:<26} pass {passes[case_id]}/{len(lengths)} | completion min {min(lengths)} median {median(lengths)} max {max(lengths)} mean {mean(lengths):.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
