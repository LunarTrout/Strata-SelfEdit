"""Count repeated identical workspace writes per recorded leg.

Why this exists. Redundant rewriting is the measured mechanism that consumes budget on failing legs.

Usage:  python tools/rank-identical-rewrites.py <trial_id>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    path = ROOT / "trials" / sys.argv[1]
    rows = []
    for leg in sorted(path.glob("*.base.json")):
        body = json.loads(leg.read_text(encoding="utf-8"))
        seen: list[str] = []
        duplicates = 0
        for event in body.get("events") or []:
            action = event.get("action") or {}
            if action.get("tool") != "trial_workspace":
                continue
            args = action.get("args") or {}
            if args.get("op") != "write":
                continue
            key = json.dumps(args, sort_keys=True)
            if key in seen:
                duplicates += 1
            seen.append(key)
        rows.append(dict(case=leg.name[: -len(".base.json")], writes=len(seen),
                         duplicates=duplicates, steps=body.get("steps"), finish=body.get("finish")))
    print(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
