"""Predict which verifiable property a failing answer violates using only demonstrations.

Usage:  python tools/predict-violation-before-answer.py <trial_id> <case>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def shape(grid):
    if not isinstance(grid, list):
        return "scalar"
    if not grid:
        return "empty"
    if isinstance(grid[0], list):
        rows = {len(row) for row in grid if isinstance(row, list)}
        return f"{len(grid)}x{sorted(rows)}"
    return f"flat[{len(grid)}]"


def main() -> int:
    trial, case = sys.argv[1], sys.argv[2]
    body = json.loads((ROOT / "trials" / trial / f"{case}.base.json").read_text(encoding="utf-8"))
    task = json.loads(body["files"]["task.json"])
    answer = json.loads(body["files"]["answer.json"])
    train_shapes = [shape(pair["input"]) + " -> " + shape(pair["output"]) for pair in task.get("train", [])]
    test_shape = shape(task["test"][0]["input"]) if task.get("test") else None
    print(json.dumps({"train": train_shapes, "test_input": test_shape, "answer": shape(answer)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
