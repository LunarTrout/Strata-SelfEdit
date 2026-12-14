"""Compare candidate answer length between passing and failing legs of one trial.

Why this exists. Uniform shortfalls on ordering raise the question of whether coding failures truncate too.

Usage:  python tools/length-by-outcome.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import sys
from statistics import mean, median
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    for trial_id in (sys.argv[1:] or []):
        pairs_path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not pairs_path.is_file():
            continue
        passing: list[int] = []
        failing: list[int] = []
        for pair in json.loads(pairs_path.read_text(encoding="utf-8")).get("pairs") or []:
            graders = pair.get("candidate_graders") or []
            leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.candidate.json"
            if not leg_path.is_file() or not graders:
                continue
            content = str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or "")
            (passing if all(g.get("passed") for g in graders) else failing).append(len(content))
        def describe(values: list[int]) -> str:
            return f"n={len(values)} mean {mean(values):.0f} median {median(values):.0f}" if values else "n=0"
        print(f"{trial_id[:8]}: passing {describe(passing)} | failing {describe(failing)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
