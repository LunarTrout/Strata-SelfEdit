"""Count surviving expected names in the final answer line for base and candidate legs alike.

Why this exists. A uniform shortfall must be shown against unedited answers to prove the edit causes it.

Usage:  python tools/shortfall-both-sides.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def last_bracket_line(content: str) -> str:
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    for line in reversed(lines):
        if "[" in line and "]" in line:
            return line
    return ""


def main() -> int:
    for trial_id in (sys.argv[1:] or []):
        pairs_path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not pairs_path.is_file():
            continue
        counts: Counter[str] = Counter()
        for pair in json.loads(pairs_path.read_text(encoding="utf-8")).get("pairs") or []:
            detail = next((str(g.get("detail") or "")
                           for g in (pair.get("candidate_graders") or []) if not g.get("passed")), "")
            match = re.search(r"must contain '(\[[^']*\])'", detail)
            if not match:
                continue
            expected = [w.strip().lower() for w in match.group(1).strip("[]").split(",")]
            for side, label in (("base", "base"), ("candidate", "cand")):
                leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.{side}.json"
                if not leg_path.is_file():
                    continue
                content = str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or "")
                answer = last_bracket_line(content).lower()
                present = sum(1 for name in expected if name in answer)
                counts[f"{label}:{present}of{len(expected)}"] += 1
        print(f"{trial_id[:8]}: {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
