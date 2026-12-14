"""Measure how well a written answer reproduces transformation consistency across demonstrations.

Prediction: failing answers should disagree with training pairs more often than passing ones.

Usage:  python tools/answer-consistency-with-train.py
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rows(grid):
    return [tuple(row) for row in grid if isinstance(row, list)] if isinstance(grid, list) else []


def main() -> int:
    groups: dict[str, list[float]] = defaultdict(list)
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
            pairs = parsed_task.get("train") or []
            if not pairs:
                continue
            sizes = {len(rows(pair["input"])) for pair in pairs}
            sizes.update(len(rows(pair["output"])) for pair in pairs)
            groups[str(verdicts.get(case))].append(min(sizes) / max(sizes) if sizes and min(sizes) else 0.0)
    print(json.dumps({k: dict(n=len(v), median_consistency=round(statistics.median(v), 3))
                      for k, v in sorted(groups.items())}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
