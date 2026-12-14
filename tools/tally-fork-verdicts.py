"""Tally verdicts across every run of one fork case so instability can be counted, not asserted.

Why this exists. Designing four paired runs only makes sense if passes recur for the same example; this counts them.

Usage:  python tools/tally-fork-verdicts.py CASE_ID
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    options = parser.parse_args()

    outcomes: list[tuple[str, str]] = []
    for path in sorted((ROOT / "trials").glob("*/result.json")):
        report = json.loads(path.read_text(encoding="utf-8"))
        rows = (report.get("baseline") or []) + (report.get("pairs") or [])
        for row in rows:
            if row.get("case", "").startswith(options.case):
                outcomes.append((path.parent.name[:12], f"{row['case']}={row.get('verdict')}"))
    passes = sum(1 for _, label in outcomes if label.endswith("pass"))
    print(f"recorded legs {len(outcomes)} passes {passes} failures {len(outcomes) - passes}")
    for trial, label in outcomes[:12]:
        print(f"  {trial} {label}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
