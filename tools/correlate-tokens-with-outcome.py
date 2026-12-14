"""Relate candidate leg length to whether it passed, across paired runs of one dose.

Usage:  python tools/correlate-tokens-with-outcome.py TRIAL_ID=LABEL [TRIAL_ID=LABEL ...]
"""

from __future__ import annotations

import json
import sys
from statistics import mean
from scipy import stats
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    lengths: list[int] = []
    outcomes: list[int] = []
    for spec in (sys.argv[1:] or []):
        trial_id, _, _label = spec.partition("=")
        path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for pair in data.get("pairs") or []:
            leg = pair.get("candidate") or {}
            usage = leg.get("usage") or {}
            completion = int(usage.get("completion_tokens") or 0)
            passed = all(g.get("passed") for g in (pair.get("candidate_graders") or [{"passed": False}]))
            if completion:
                lengths.append(completion)
                outcomes.append(int(passed))

    if len(lengths) < 4:
        print(f"only {len(lengths)} usable legs")
        return 1
    r, p = stats.pointbiserialr(outcomes, lengths)
    print(f"legs {len(lengths)} | passed mean tokens {mean([l for l, o in zip(lengths, outcomes) if o]):.0f} "
          f"| failed mean {mean([l for l, o in zip(lengths, outcomes) if not o]):.0f}")
    print(f"point-biserial r={r:.3f} p={p:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
