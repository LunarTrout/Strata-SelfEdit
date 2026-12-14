"""Show the action sequence of a leg so identical rewrites can be checked against intervening observations.

Why this exists. The expensive pass rewrote check.py byte-identically seven times. If two identical writes follow
each other with no shell run between them, the model never looked at the failure that prompted a change; if every
rewrite follows a run_shell, verification did converge on nothing but the model was reading.

Usage:  python tools/did-it-read-the-error.py TRIAL_ID CASE
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    trial_id, case = sys.argv[1], sys.argv[2]
    leg = json.loads((ROOT / "trials" / trial_id / f"{case}.base.json").read_text(encoding="utf-8"))
    events = [e for e in (leg.get("events") or []) if isinstance(e, dict)]
    previous_tool = None
    blind_streak = 0
    for index, event in enumerate(events):
        action = event.get("action")
        # The last event carries no tool key, so the label must survive a None.
        name = str(action.get("tool")) if isinstance(action, dict) and action.get("tool") else "final/none"
        args = action.get("args") if isinstance(action, dict) and isinstance(action.get("args"), dict) else {}
        target = args.get("path") or args.get("command") or ""
        note = ""
        if name == "write_file" and previous_tool != "run_shell":
            blind_streak += 1
            note = f"  <- write without intervening run_shell (streak {blind_streak})"
        elif name == "run_shell":
            blind_streak = 0
        previous_tool = name
        print(f"  {index + 1:>3} {name:<12} {str(target)[:70]}{note}")
    print(f"\nevents: {len(events)}; final answer present: {bool(leg.get('final'))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
