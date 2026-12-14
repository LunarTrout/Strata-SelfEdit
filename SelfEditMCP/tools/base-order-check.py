"""Check base legs in the same batches produce the expected order, so the fault belongs to the edit.

Usage:  python tools/base-order-check.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ascii_safe(text: str) -> str:
    return text.encode("ascii", "replace").decode("ascii")


def main() -> int:
    for trial_id in (sys.argv[1:] or ["0493938651fef7b10fc74a35"]):
        pairs_path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not pairs_path.is_file():
            continue
        pairs = json.loads(pairs_path.read_text(encoding="utf-8")).get("pairs") or []
        matched = reversed_ = other = 0
        for pair in pairs:
            graders = pair.get("base_graders") or []
            detail = next((str(g.get("detail") or "") for g in graders if not g.get("passed")), "")
            cand_detail = next((str(g.get("detail") or "") for g in (pair.get("candidate_graders") or []) if not g.get("passed")), "")
            source = detail or cand_detail
            match = re.search(r"must contain '(\[[^']*\])'", source)
            if not match:
                continue
            expected = [w.strip() for w in match.group(1).strip("[]").split(",")]
            leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.base.json"
            content = str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or "") if leg_path.is_file() else ""
            order = sorted(((content.lower().find(n.lower()), n) for n in expected))
            produced = [n for pos, n in order if pos >= 0]
            if produced == expected:
                matched += 1
            elif produced == expected[::-1]:
                reversed_ += 1
            else:
                other += 1
        print(f"{trial_id[:8]}: base legs matching expected {matched}, reversed {reversed_}, other {other}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
