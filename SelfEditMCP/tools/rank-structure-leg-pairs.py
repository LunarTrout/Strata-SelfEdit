"""Compare written grid structure between failing and passing legs inside recorded runs.

Why this exists. A direction that targets presentation needs one run holding both shapes.

Usage:  python tools/rank-structure-leg-pairs.py [trial_id]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def written_shape(text: str) -> str:
    grids = re.findall(r"\[\s*\[", text)
    if not grids:
        return "none"
    return "flat" if text.lstrip().startswith("[[") else "listed"


def main() -> int:
    trial = sys.argv[1] if len(sys.argv) > 1 else None
    rows = []
    targets = [ROOT / "trials" / trial] if trial else sorted(ROOT.glob("trials/*/"))[-8:]
    for path in targets:
        result = path / "result.json"
        if not result.exists():
            continue
        document = json.loads(result.read_text(encoding="utf-8"))
        verdicts = {str(entry.get("case")): entry.get("verdict") for entry in (document.get("cases") or [])}
        for leg in sorted(path.glob("*.base.json")):
            case = leg.name[: -len(".base.json")]
            body = json.loads(leg.read_text(encoding="utf-8"))
            text = str(body.get("content") or "")
            rows.append(dict(trial=path.name[:12], case=case, verdict=verdicts.get(case), shape=written_shape(text)))
    print(json.dumps(rows[-16:], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
