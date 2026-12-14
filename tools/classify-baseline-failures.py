"""Classify failing legs of a baseline run from their recorded base artifacts.

Why this exists. Baseline runs have no pairs file, so earlier readers cannot inspect them.

Usage:  python tools/classify-baseline-failures.py <trial_id>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    path = ROOT / "trials" / sys.argv[1]
    rows = []
    for leg in sorted(path.glob("*.base.json")):
        body = json.loads(leg.read_text(encoding="utf-8"))
        events = body.get("events") or []
        writes = sum(1 for event in events if isinstance(event, dict) and "write" in str(event.get("tool", "")))
        text = str(body.get("content") or "")
        rows.append(dict(case=leg.name[: -len(".base.json")], finish=body.get("finish"),
                         wall=bool(body.get("budget_wall")), writes=writes, chars=len(text)))
    print(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
