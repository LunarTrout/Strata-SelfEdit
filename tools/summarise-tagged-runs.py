"""Combine the two tagged sorting runs into one table of token savings and verdict mixtures.

Usage:  python tools/summarise-tagged-runs.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import sys
from statistics import mean, pstdev
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ids = sys.argv[1:] or ["c733e9373b3c1d02a61034a0", "57d259b3a021f5fe32e3fa46"]
    savings: list[int] = []
    totals = {"wins": 0, "losses": 0, "ties": 0, "both_failed": 0, "comparable": 0}
    for trial_id in ids:
        result_path = ROOT / "trials" / trial_id / "result.json"
        summary = json.loads(result_path.read_text(encoding="utf-8"))["summary"]
        for family in summary["families"].values():
            if family["both_pass"]:
                savings.append(family["tokens_saved_on_joint_pass"])
        for key in totals:
            totals[key] += summary.get(key, 0)
        print(f"{trial_id[:8]}: wins {summary['wins']} losses {summary['losses']} ties {summary['ties']} "
              f"both_failed {summary['both_failed']} cached-base {summary['base_reused']}")

    print(f"\njoint-pass savings: {sorted(savings)}")
    if len(savings) > 1:
        sd = pstdev(savings)
        print(f"mean {mean(savings):.0f} sd {sd:.0f} -> standard error {sd / len(savings) ** 0.5:.0f}, "
              f"ratio mean/SE {mean(savings) / (sd / len(savings) ** 0.5):.1f}")
    print(f"totals: {totals}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
