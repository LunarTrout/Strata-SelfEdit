"""Report token spend per leg of a baseline run.

Why this exists. Baseline runs lack the pairs file other readers depend on.

Usage:  python tools/spend-per-leg-baseline.py <trial_id>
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
        usage = body.get("usage") or {}
        details = usage.get("completion_tokens_details") or {}
        rows.append(dict(case=leg.name[: -len(".base.json")],
                         completion=usage.get("completion_tokens"),
                         reasoning=details.get("reasoning_tokens"),
                         think=body.get("think_tokens"), steps=body.get("steps"),
                         finish=body.get("finish")))
    print(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
