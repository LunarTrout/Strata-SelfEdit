"""Recount content failures after normalising a missing outer array offline.

Prediction: some legs labelled as different content are only missing the enclosing list.

Usage:  python tools/recount-wrapper-class.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    rows = []
    for leg in sorted(ROOT.glob("trials/*/arc-*.base.json")):
        body = json.loads(leg.read_text(encoding="utf-8"))
        files = body.get("files") or {}
        answer = files.get("answer.json")
        if not isinstance(answer, str):
            continue
        text = answer.strip()
        if not text.startswith("["):
            rows.append((str(leg.relative_to(ROOT)), "no_grid"))
            continue
        depth = 0
        for char in text:
            if char == "[":
                depth += 1
            elif char == "]":
                depth -= 1
            if depth == 0:
                break
        rows.append((str(leg.relative_to(ROOT)), "flat" if depth == 2 else "listed"))
    counts = {"flat": 0, "listed": 0, "no_grid": 0}
    for _, shape in rows:
        counts[shape] += 1
    print(json.dumps({"legs": len(rows), "counts": counts}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
