"""Aggregate every tagged paired trial into one table of dose, task family and verdict counts.

Usage:  python tools/aggregate-tagged-trials.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADAPTERS = {"c50c90fe0413875d88f3e874": "+20", "b3fbfaa66bb63b7c76c627fd": "-20",
            "2eb2f4c1f92bbbb2e5b89452": "-8"}


def family(case: str) -> str:
    if "2048-move" in case:
        return "orientation/coding"
    if "linguini" in case or "dyck" in case or "hyperbaton" in case:
        return "structural/lexical"
    return "sorting/boolean"


def main() -> int:
    rows = []
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        summary = result.get("summary") or {}
        dose = ADAPTERS.get(summary.get("adapter") or "")
        pairs = summary.get("pairs") or 0
        if not dose or not pairs:
            continue
        entries = list(result.get("pairs") or []) + list(result.get("baseline") or [])
        cases = [str(e.get("case", "")) for e in entries if e.get("case")]
        fam = family(cases[0]) if cases else "?"
        rows.append((dose, fam, pairs, summary.get("wins", 0), summary.get("losses", 0),
                     summary.get("ties", 0), summary.get("both_failed", 0)))

    print(f"{'dose':>5} {'family':<20} {'pairs':>6} {'wins':>5} {'losses':>7} {'ties':>5} {'bothfail':>8}")
    for dose, fam, pairs, wins, losses, ties, both in sorted(rows):
        print(f"{dose:>5} {fam:<20} {pairs:>6} {wins:>5} {losses:>7} {ties:>5} {both:>8}")
    print(f"\ntrials aggregated: {len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
