"""Append the paired outcome of both fitted candidates to the experience log.

Why this exists. Fit error did not predict benefit, and both failures shared a presentation class.

Usage:  python tools/append-two-fitted-candidates.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"

SECTION = """
## Fitted directions from matched decode rows fail on structure

Both a late attention candidate and a recurrent candidate were fitted from two matched failure and success rows with one
protected row, then judged against their actual parent on an executable contract. Each produced mixed outcomes rather
than gains: one repaired a puzzle while the other regressed a passing leg, and the recurrent candidate tied its control
while spending more tokens. Comparing first divergent actions shows both wrote bare grids or several grids where the
parent wrote a list of grids, the presentation class measured earlier on untouched examples. Lower fit error did not
predict usefulness, so these directions are recorded as noise until a mechanism targets structure explicitly.
"""


def main() -> int:
    text = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
    if SECTION.strip() in text:
        print("section already present")
        return 0
    TARGET.write_text(text.rstrip() + "\n" + SECTION, encoding="utf-8")
    print(f"appended {len(SECTION.splitlines())} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
