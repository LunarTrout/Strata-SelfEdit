"""Print the raw first reply of a workspace leg, so a step-1 termination can be read rather than inferred.

Why this exists. Trial 99fed2cd ended after one step with the transcript line 'step 1: final "I'll start by
inspecting the sandbox..."'. Whether the model emitted a terminal action or the parser invented one changes the
finding completely, and only the stored response text settles it.

Usage:  python tools/show-first-reply.py TRIAL_ID CASE
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    trial_id, case = sys.argv[1], sys.argv[2]
    path = ROOT / "trials" / trial_id / f"{case}.base.json"
    leg = json.loads(path.read_text(encoding="utf-8"))
    events = [e for e in (leg.get("events") or []) if isinstance(e, dict)]
    print(f"events: {len(events)}")
    for index, event in enumerate(events[:3]):
        response = str(event.get("response") or "")
        action = event.get("action")
        print(f"--- event {index} keys={sorted(event.keys())}")
        print(f"    action type={type(action).__name__} value={json.dumps(action, ensure_ascii=False)[:220]}")
        print(f"    response head: {response[:400]!r}")
        print(f"    response contains a final key: {'final' in response}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
