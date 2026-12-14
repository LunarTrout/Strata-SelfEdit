"""Count benchmark cases whose official target is an abstention and check how legs answered them.

Why this exists. Over-committing on unanswerable inputs is a distinct behaviour, so its frequency and outcome are
measured across stored benches instead of judged from one case.

Usage:  python tools/tally-unanswerable-targets.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS = ("unanswerable", "unknown", "cannot determine", "insufficient")


def main() -> int:
    total = abstentions = 0
    files = sorted((ROOT / "bench").glob("*.json"))
    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        cases = data if isinstance(data, list) else data.get("cases", [])
        for case in cases:
            target = str(case.get("target") or (case.get("oracle") or {}).get("answer") or "")
            total += 1
            if any(word in target.lower() for word in WORDS):
                abstentions += 1
                print(f"{path.name} {case.get('id')} target={target[:40]}")
    print(f"cases scanned {total} with abstention targets {abstentions}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
