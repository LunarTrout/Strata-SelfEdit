"""Show what a lost pair looks like from inside: answer snippets and any grader detail for the positive dose runs.

Usage:  python tools/inspect-plus-dose-failures.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ids = sys.argv[1:] or ["09debfb5a12ce7979344badd", "a88f0577b3f8d1606351497a"]
    for trial_id in ids:
        result_path = ROOT / "trials" / trial_id / "result.json"
        if not result_path.is_file():
            print(f"{trial_id[:8]}: missing")
            continue
        result = json.loads(result_path.read_text(encoding="utf-8"))
        print(f"== {trial_id[:8]} ==")
        for entry in result.get("pairs") or []:
            verdict = entry.get("verdict")
            base, cand = entry.get("base") or {}, entry.get("candidate") or {}
            print(f"  {entry.get('case')} -> {verdict}")
            for name, leg in (("base", base), ("cand", cand)):
                if not leg:
                    continue
                answer = str(leg.get("answer") or leg.get("output") or "")
                detail = str((leg.get("grader") or {}).get("detail") or leg.get("reason") or "")[:160]
                usage = leg.get("usage") or {}
                print(f"     {name}: {usage.get('completion_tokens')} tok | answer {answer[:120]!r} | detail {detail!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
