"""Count failing grader legs separately for base and candidate sides of paired runs.

Usage:  python tools/count-failures-per-side.py TRIAL_ID=LABEL [TRIAL_ID=LABEL ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    specs = sys.argv[1:] or ["6bb3123e19d7b59fd9853324=m20", "09debfb5a12ce7979344badd=plus20"]
    for spec in specs:
        trial_id, _, label = spec.partition("=")
        path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not path.is_file():
            print(f"{label or trial_id[:8]}: no pairs file")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        pairs = data.get("pairs") or []
        base_fail = sum(1 for p in pairs for g in (p.get("base_graders") or []) if not g.get("passed"))
        cand_fail = sum(1 for p in pairs for g in (p.get("candidate_graders") or []) if not g.get("passed"))
        print(f"{label or trial_id[:8]}: {len(pairs)} pairs | base failures {base_fail} | candidate failures {cand_fail}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
