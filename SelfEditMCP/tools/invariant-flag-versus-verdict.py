"""Flag answers violating a colour multiset invariant derived from demonstrations only.

Prediction: if the invariant tracks failures, flags should concentrate among them.

Usage:  python tools/invariant-flag-versus-verdict.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def flatten(grid):
    if isinstance(grid, list):
        out = []
        for item in grid:
            out.extend(flatten(item))
        return out
    return [grid]


def multiset(grid) -> Counter:
    return Counter(flatten(grid))


def main() -> int:
    counts: Counter[tuple] = Counter()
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
            expected: Counter = Counter()
            for pair in pairs:
                expected += multiset(pair["output"])
            actual = multiset(parsed_answer)
            violation = bool(actual) and (actual != expected)
            counts[(str(verdicts.get(case)), violation)] += 1
    ordered = sorted(counts.items(), key=lambda item: (str(item[0][0]), item[0][1]))
    print(json.dumps({f"verdict={v}|violates={x}": n for (v, x), n in ordered}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
