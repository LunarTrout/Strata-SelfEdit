"""Count row collapsing answers by verdict.

Usage:  python tools/collapse-versus-verdict.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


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
            tests = parsed_task.get("test") or []
            if not tests:
                continue
            grid = tests[0].get("input")
            if not isinstance(grid, list) or not grid:
                continue
            collapsed = isinstance(parsed_answer, list) and len(parsed_answer) < len(grid)
            counts[(str(verdicts.get(case)), collapsed)] += 1
    print(json.dumps({f"verdict={v}|collapsed={c}": n for (v, c), n in sorted(counts.items())}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
