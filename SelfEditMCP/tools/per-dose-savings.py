"""Show joint-pass token savings separately for each dose so sign and magnitude can be compared.

Usage:  python tools/per-dose-savings.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import sys
from statistics import mean, pstdev
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    for trial_id in (sys.argv[1:] or []):
        summary = json.loads((ROOT / "trials" / trial_id / "result.json").read_text(encoding="utf-8"))["summary"]
        values = [f["tokens_saved_on_joint_pass"] for f in summary["families"].values() if f["both_pass"]]
        label = f"{summary['adapter'][:8]} ({trial_id[:8]})"
        print(f"{label}: {len(values)} joint passes, savings {sorted(values)}")
        if len(values) > 1:
            sd = pstdev(values)
            print(f"   mean {mean(values):.0f} sd {sd:.0f} SE {sd / len(values) ** 0.5:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
