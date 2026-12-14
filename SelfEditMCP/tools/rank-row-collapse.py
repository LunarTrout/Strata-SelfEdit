"""Count legs whose written answer collapses rows relative to the test input.

Prediction: collapse should be a measurable share of recorded failures.

Usage:  python tools/rank-row-collapse.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    total = collapsed = 0
    for leg in sorted(ROOT.glob("trials/*/*.base.json")):
        body = json.loads(leg.read_text(encoding="utf-8"))
        files = body.get("files") or {}
        task, answer = files.get("task.json"), files.get("answer.json")
        if not isinstance(task, str) or not isinstance(answer, str):
            continue
        try:
            parsed_task, parsed_answer = json.loads(task), json.loads(answer)
        except Exception:
            continue
        tests = parsed_task.get("test") or []
        if not tests:
            continue
        grid = tests[0].get("input")
        if not isinstance(grid, list) or not grid or not isinstance(grid[0], list):
            continue
        total += 1
        if isinstance(parsed_answer, list) and len(parsed_answer) < len(grid):
            collapsed += 1
    print(json.dumps({"legs": total, "row_collapse": collapsed}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
