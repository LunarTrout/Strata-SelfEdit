"""Classify ordering failures as swaps, omissions or additions by comparing produced lists to expected.

Usage:  python tools/characterise-ordering-errors.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ascii_safe(text: str) -> str:
    return text.encode("ascii", "replace").decode("ascii")


def main() -> int:
    kinds: Counter[str] = Counter()
    for trial_id in (sys.argv[1:] or ["0493938651fef7b10fc74a35"]):
        pairs_path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not pairs_path.is_file():
            continue
        pairs = json.loads(pairs_path.read_text(encoding="utf-8")).get("pairs") or []
        for pair in pairs:
            graders = pair.get("candidate_graders") or []
            if all(g.get("passed") for g in graders) and graders:
                continue
            detail = next((str(g.get("detail") or "") for g in graders if not g.get("passed")), "")
            match = re.search(r"must contain '(\[[^']*\])'", detail)
            if not match:
                kinds["unclassified"] += 1
                continue
            expected = [w.strip() for w in match.group(1).strip("[]").split(",")]
            leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.candidate.json"
            content = str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or "") if leg_path.is_file() else ""
            names = [n for n in expected if n.lower() in content.lower()]
            missing = len(expected) - len(names)
            if missing == 0:
                kinds["present_but_order_or_format"] += 1
            elif missing == 1:
                kinds["one_missing"] += 1
            else:
                kinds[f"{missing}_missing"] += 1
    print(f"ordering failure kinds: {dict(kinds)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
