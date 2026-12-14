"""Count bare versus listed grid answers on parent and candidate legs.

Why this exists. Regressions appeared to travel through output structure, so the rate must be measured per side.

Usage:  python tools/structure-by-side.py <trial_id> [<phase>]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def shape(text: str) -> str:
    body = text.strip()
    if not body.startswith("["):
        return "no_grid"
    depth = 0
    for char in body:
        if char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
        if depth == 0:
            break
    return "bare" if depth == 2 else "listed"


def main() -> int:
    trial = sys.argv[1]
    path = ROOT / "trials" / trial
    rows = {"base": {"listed": 0, "bare": 0, "no_grid": 0}, "candidate": {"listed": 0, "bare": 0, "no_grid": 0}}
    for leg in sorted(path.glob("*.json")):
        side = "candidate" if leg.name.endswith(".candidate.json") else ("base" if leg.name.endswith(".base.json") else None)
        if side is None:
            continue
        body = json.loads(leg.read_text(encoding="utf-8"))
        written = ""
        for event in body.get("events") or []:
            args = (event.get("action") or {}).get("args") or {}
            if args.get("op") == "write":
                written = str(args.get("content") or "")
        rows[side][shape(written)] += 1
    print(json.dumps(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
