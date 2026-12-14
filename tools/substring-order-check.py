"""Test whether legs contain the expected sequence or its reversal as an exact substring.

Why this exists. Position extraction from free text disagreed with grading; literal substring testing matches the oracle.

Usage:  python tools/substring-order-check.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    for trial_id in (sys.argv[1:] or ["0493938651fef7b10fc74a35"]):
        pairs_path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not pairs_path.is_file():
            continue
        pairs = json.loads(pairs_path.read_text(encoding="utf-8")).get("pairs") or []
        counts = {"base_expected": 0, "base_reversed": 0, "cand_expected": 0, "cand_reversed": 0}
        for pair in pairs:
            detail = next((str(g.get("detail") or "") for g in (pair.get("candidate_graders") or []) if not g.get("passed")), "")
            match = re.search(r"must contain '(\[[^']*\])'", detail)
            if not match:
                continue
            expected = ", ".join(w.strip() for w in match.group(1).strip("[]").split(","))
            reversed_seq = ", ".join(reversed([w.strip() for w in match.group(1).strip("[]").split(",")]))
            for side, key_exp, key_rev in (("base", "base_expected", "base_reversed"),
                                           ("candidate", "cand_expected", "cand_reversed")):
                leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.{side}.json"
                if not leg_path.is_file():
                    continue
                content = str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or "")
                if expected in content:
                    counts[key_exp] += 1
                elif reversed_seq in content:
                    counts[key_rev] += 1
        print(f"{trial_id[:8]}: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
