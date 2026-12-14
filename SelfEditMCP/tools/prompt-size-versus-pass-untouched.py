"""Compare prompt size between solved and unsolved untouched examples.

Why this exists. Difficulty may be predicted by task size rather than budget.

Usage:  python tools/prompt-size-versus-pass-untouched.py
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = [
    "4d147efe3e238029066fd352",
    "c6c7798d7e895d962fd70d75",
    "f7109e1fa580cfd28f71cdee",
    "e981c65ec0284ec5b0417dab",
]


def main() -> int:
    rows = []
    for run in RUNS:
        path = ROOT / "trials" / run / "result.json"
        if not path.exists():
            continue
        document = json.loads(path.read_text(encoding="utf-8"))
        verdicts = {}
        for entry in (document.get("baseline") or document.get("cases") or []):
            if entry.get("verdict"):
                verdicts[str(entry.get("case"))] = entry.get("verdict")
        for leg in sorted(path.parent.glob("*.base.json")):
            body = json.loads(leg.read_text(encoding="utf-8"))
            usage = body.get("usage") or {}
            case = leg.name[: -len(".base.json")]
            rows.append((usage.get("prompt_tokens"), verdicts.get(case)))
    passes = [size for size, verdict in rows if verdict == "pass" and size]
    fails = [size for size, verdict in rows if verdict == "fail" and size]
    print(json.dumps({
        "legs": len(rows),
        "pass_median_prompt": statistics.median(passes) if passes else None,
        "fail_median_prompt": statistics.median(fails) if fails else None,
        "pass_range": [min(passes), max(passes)] if passes else None,
        "fail_range": [min(fails), max(fails)] if fails else None,
    }, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
