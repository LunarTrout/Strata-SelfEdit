"""Count recorded answers whose grid dimensions disagree with the task input.

Prediction: a share of content failures is detectable from shapes alone.

Usage:  python tools/rank-shape-mismatches.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def dims(grid) -> tuple[int, int]:
    if not isinstance(grid, list) or not grid or not isinstance(grid[0], list):
        return (-1, -1)
    return len(grid), len(grid[0])


def main() -> int:
    mismatches = checked = 0
    for leg in sorted(ROOT.glob("trials/*/arc-*.base.json")):
        body = json.loads(leg.read_text(encoding="utf-8"))
        files = body.get("files") or {}
        task, answer = files.get("task.json"), files.get("answer.json")
        if not isinstance(task, str) or not isinstance(answer, str):
            continue
        try:
            parsed_task = json.loads(task)
            parsed_answer = json.loads(answer)
        except Exception:
            continue
        tests = parsed_task.get("test") or []
        if not tests:
            continue
        checked += 1
        rows = parsed_answer[0] if isinstance(parsed_answer[0], list) else parsed_answer
        expected = dims(tests[0]["input"])
        actual = dims(rows)
        if actual != expected and actual[0] > 0:
            mismatches += 1
    print(json.dumps({"checked": checked, "shape_mismatch": mismatches}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
