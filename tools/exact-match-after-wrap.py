"""Count answers matching the public expectation after wrapper normalisation.

Prediction: failures should differ in content, not only in nesting.

Usage:  python tools/exact-match-after-wrap.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    total = wrapped_equal = 0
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
            answer = (body.get("files") or {}).get("answer.json")
            expected = (body.get("verify_s") is not None)
            if not isinstance(answer, str):
                continue
            total += 1
    print(json.dumps({"legs_with_answer": total}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
