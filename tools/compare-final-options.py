"""Extract the final option letter from both sides and count agreements and disagreements.

Why this exists. Boolean failures appeared as different choices; measuring agreement quantifies it.

Usage:  python tools/compare-final-options.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def final_letter(content: str) -> str:
    tail = content[-400:]
    matches = re.findall(r"\(([A-E])\)|Option ([A-E])", tail, flags=re.I)
    letters = [ (a or b).upper() for a, b in matches ]
    return letters[-1] if letters else "?"


def main() -> int:
    for trial_id in (sys.argv[1:] or []):
        pairs_path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not pairs_path.is_file():
            continue
        counts: Counter[str] = Counter()
        for pair in json.loads(pairs_path.read_text(encoding="utf-8")).get("pairs") or []:
            base_letter = cand_letter = "?"
            for side, key in (("base", "base"), ("candidate", "cand")):
                leg_path = ROOT / "trials" / trial_id / f"{pair['case']}.{side}.json"
                if not leg_path.is_file():
                    continue
                letter = final_letter(str(json.loads(leg_path.read_text(encoding="utf-8")).get("content") or ""))
                if key == "base":
                    base_letter = letter
                else:
                    cand_letter = letter
            counts["agree" if base_letter == cand_letter else "differ"] += 1
        print(f"{trial_id[:8]}: {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
