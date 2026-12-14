"""Compare answer shape with the majority demonstration output shape by verdict.

Prediction: agreement should be higher among passing legs if it is a usable target.

Usage:  python tools/demonstrated-shape-agreement.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def shape(grid):
    if not isinstance(grid, list):
        return "scalar"
    if not grid:
        return "empty"
    if isinstance(grid[0], list):
        widths = sorted({len(row) for row in grid if isinstance(row, list)})
        return f"{len(grid)}x{widths[0]}"
    return f"flat[{len(grid)}]"


def main() -> int:
    counts: dict[str, Counter] = defaultdict(Counter)
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        document = json.loads(result_path.read_text(encoding="utf-8"))
        verdicts = {}
        for entry in (document.get("cases") or []) + (document.get("baseline") or []):
            if entry.get("verdict"):
                verdicts[str(entry.get("case"))] = entry.get("verdict")
        folder = result_path.parent
        for leg in sorted(folder.glob("*.base.json")):
            case = leg.name[: -len(".base.json")]
            body = json.loads(leg.read_text(encoding="utf-8"))
            files = body.get("files") or {}
            task, answer = files.get("task.json"), files.get("answer.json")
            if not isinstance(task, str) or not isinstance(answer, str):
                continue
            parsed_task, parsed_answer = json.loads(task), json.loads(answer)
            outputs = [shape(pair["output"]) for pair in (parsed_task.get("train") or [])]
            if not outputs:
                continue
            majority = Counter(outputs).most_common(1)[0][0]
            counts[str(verdicts.get(case))]["agree" if shape(parsed_answer) == majority else "differ"] += 1
    print(json.dumps({k: dict(v) for k, v in sorted(counts.items())}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
