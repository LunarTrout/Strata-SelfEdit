"""Check whether shape mismatches coincide with failing verdicts.

Prediction: mismatched shapes should concentrate among failures if the property matters.

Usage:  python tools/shape-mismatch-versus-verdict.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def dims(grid) -> tuple[int, int]:
    if not isinstance(grid, list) or not grid or not isinstance(grid[0], list):
        return (-1, -1)
    return len(grid), len(grid[0])


def main() -> int:
    counts: Counter[str] = Counter()
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        try:
            document = json.loads(result_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        verdicts = {}
        for entry in (document.get("cases") or []) + (document.get("baseline") or []):
            if entry.get("verdict"):
                verdicts[str(entry.get("case"))] = entry.get("verdict")
        folder = result_path.parent
        for leg in sorted(folder.glob("arc-*.base.json")):
            case = leg.name[: -len(".base.json")]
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
            rows = parsed_answer[0] if isinstance(parsed_answer[0], list) else parsed_answer
            mismatch = dims(rows) != dims(tests[0]["input"]) and dims(rows)[0] > 0
            counts[(verdicts.get(case), bool(mismatch))] += 1
    ordered = sorted(counts.items(), key=lambda item: (str(item[0][0]), item[0][1]))
    print(json.dumps({f"{verdict}|mismatch={mismatch}": n for (verdict, mismatch), n in ordered}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
