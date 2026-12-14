"""Compare how rare the written values are within demonstrations, by verdict.

Prediction: failing answers should introduce values absent from demonstrations more often.

Usage:  python tools/rarity-of-values-by-verdict.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def flatten(grid):
    if isinstance(grid, list):
        out = []
        for item in grid:
            out.extend(flatten(item))
        return out
    return [grid]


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
            known = Counter()
            for pair in (parsed_task.get("train") or []):
                known.update(flatten(pair["input"]))
                known.update(flatten(pair["output"]))
            written = flatten(parsed_answer)
            if not written or not known:
                continue
            groups[str(verdicts.get(case))].append(sum(1 for value in written if value not in known) / len(written))
    print(json.dumps({k: dict(n=len(v), median_new_share=round(sorted(v)[len(v) // 2], 3))
                      for k, v in sorted(groups.items())}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
