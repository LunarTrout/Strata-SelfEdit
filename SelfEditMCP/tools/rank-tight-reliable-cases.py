"""Rank bench cases by pass count and token spread so future measurements can pick a resolvable surface.

Why this exists. Two cases are known to measure edits cheaply; a scan of all recorded legs shows whether more qualify.

Usage:  python tools/rank-tight-reliable-cases.py [--min-legs 6]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from statistics import mean, pstdev
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--min-legs", type=int, default=6)
    options = parser.parse_args()

    legs: dict[str, list[int]] = defaultdict(list)
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for entry in list(result.get("baseline") or []) + list(result.get("pairs") or []):
            case_id = str(entry.get("case", ""))
            if not case_id or not (entry.get("base") or entry.get("candidate")):
                continue
            leg = entry.get("base") or entry.get("candidate")
            completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
            if completion:
                legs[case_id].append(completion)

    rows = [(case, len(v), mean(v), pstdev(v) if len(v) > 1 else 0.0, len(set(v)) / len(v))
            for case, v in legs.items() if len(v) >= options.min_legs]
    rows.sort(key=lambda row: row[4])
    print(f"{'case':<34} {'legs':>5} {'mean':>7} {'sd':>7} {'distinct/legs':>13}")
    for case, count, avg, sd, ratio in rows[:16]:
        print(f"{case:<34} {count:>5} {avg:>7.0f} {sd:>7.0f} {ratio:>13.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
