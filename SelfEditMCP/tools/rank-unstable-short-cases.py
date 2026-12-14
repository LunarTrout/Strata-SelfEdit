"""Rank compact cases that produced both outcomes across recorded legs.

Why this exists. A contrast fit needs a failure and a success leg of the same example, ideally short.

Usage:  python tools/rank-unstable-short-cases.py [limit]
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    readings: dict[str, dict[str, str]] = defaultdict(dict)
    for path in sorted((ROOT / "trials").glob("*/result.json")):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        stamp = path.parent.name[:12]
        for entry in (document.get("cases") or []):
            case = str(entry.get("case"))
            verdict = entry.get("verdict")
            usage = entry.get("usage") or {}
            if verdict in ("pass", "fail") and "arc-" in case:
                readings[case].setdefault(stamp, verdict)
    rows = []
    for case, table in readings.items():
        passes = sum(1 for value in table.values() if value == "pass")
        fails = len(table) - passes
        if passes and fails:
            rows.append((case, passes, fails, len(table)))
    rows.sort(key=lambda row: (-row[3], row[0]))
    print(json.dumps({"mixed_outcome_cases": rows[:limit]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
