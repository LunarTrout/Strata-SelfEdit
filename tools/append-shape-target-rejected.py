"""Append the rejected shape target to the handoff.

Why this exists. Several shape based properties were measured and none discriminates outcomes.

Usage:  python tools/append-shape-target-rejected.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "HANDOFF-NIGHT-2026-12-12.md"

SECTION = """
Shape targets were tested and rejected. Passing legs never match the majority demonstration output shape, colour multisets
flag every leg, row collapsing appears equally among winners, and consistency ratios run the wrong way. None of these
properties supports an edit aimed at presentation or form.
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
