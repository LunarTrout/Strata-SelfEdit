"""Test whether failing legs write an answer before checking training demonstrations.

Prediction: failures lack a verification step between reading the task and writing the answer.

Usage:  python tools/predict-check-before-write.py <trial_id> [<case>]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def timeline(body: dict) -> list[str]:
    steps = []
    for event in body.get("events") or []:
        action = event.get("action") or {}
        args = action.get("args") or {}
        op = str(args.get("op") or action.get("tool") or "?")
        path = str(args.get("path") or "")
        steps.append(f"{op}:{path}")
    return steps


def main() -> int:
    trial = ROOT / "trials" / sys.argv[1]
    verdicts = {}
    result = trial / "result.json"
    if result.exists():
        document = json.loads(result.read_text(encoding="utf-8"))
        for entry in (document.get("cases") or []) + (document.get("baseline") or []):
            verdicts[str(entry.get("case"))] = entry.get("verdict")
    rows = []
    for leg in sorted(trial.glob("*.base.json")):
        case = leg.name[: -len(".base.json")]
        if len(sys.argv) > 2 and case != sys.argv[2]:
            continue
        body = json.loads(leg.read_text(encoding="utf-8"))
        steps = timeline(body)
        answer_index = next((i for i, s in enumerate(steps) if "answer" in s), None)
        rows.append(dict(case=case, verdict=verdicts.get(case), steps=steps,
                         wrote_first=answer_index == 0 if answer_index is not None else None))
    print(json.dumps(dict(scope="External tool order only. Internal verification is unknown.", rows=rows), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
