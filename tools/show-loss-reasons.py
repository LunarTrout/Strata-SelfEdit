"""Print grader detail for each lost pair so the mechanism behind a regression becomes visible.

Usage:  python tools/show-loss-reasons.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    for trial_id in (sys.argv[1:] or ["09debfb5a12ce7979344badd"]):
        path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not path.is_file():
            print(f"{trial_id[:8]}: no pairs file")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        entries = data.get("pairs") if isinstance(data, dict) and "pairs" in data else (
            list(data.values()) if isinstance(data, dict) else list(data))
        print(f"== {trial_id[:8]}: {len(entries)} pairs ==")
        for entry in entries:
            verdict = entry.get("verdict") or entry.get("pair_verdict")
            base_g = entry.get("base_graders") or []
            cand_g = entry.get("candidate_graders") or []
            failed = [g.get("detail") for g in cand_g if not g.get("passed")]
            passed_base = all(g.get("passed") for g in base_g) if base_g else None
            print(f"  {entry.get('case')}: {verdict} | base passed {passed_base} | candidate failures {failed[:2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
