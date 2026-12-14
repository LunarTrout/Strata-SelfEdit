"""Count how often a leg answers with uncertainty where the verifier expects a concrete value.

Why this exists. Abstention is a distinct failure mode from wrong arithmetic, so its share is measured before claiming
an intervention targets it.

Usage:  python tools/count-abstentions.py [--limit 40]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNCERTAIN = re.compile(r"\bunknown\b|\bunclear\b|\binsufficient\b|\bcannot determine\b", re.IGNORECASE)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=40)
    options = parser.parse_args()

    legs = sorted((ROOT / "trials").glob("*/*.base.json"), key=lambda path: path.stat().st_mtime)
    scanned = abstaining = 0
    examples: list[str] = []
    for path in legs[-options.limit:]:
        leg = json.loads(path.read_text(encoding="utf-8"))
        text = str(leg.get("content") or "")
        scanned += 1
        if UNCERTAIN.search(text):
            abstaining += 1
            examples.append(f"{path.parent.name[:8]} {path.stem}")
    print(f"legs scanned {scanned} with uncertainty wording {abstaining}")
    for name in examples[:6]:
        print(f"  {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
