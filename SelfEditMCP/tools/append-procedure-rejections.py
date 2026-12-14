"""Append the rejected procedural explanations to the handoff.

Why this exists. The next session should not retest these properties.

Usage:  python tools/append-procedure-rejections.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "HANDOFF-NIGHT-2026-12-12.md"

SECTION = """
Procedural explanations were tested and rejected. Repeated task reads are zero for every verdict, collapsed answers occur
equally among passing legs, consistency ratios run the wrong way, and exhausted legs show fewer writes than normal ones.
Only deliberation length separates outcomes, so targeting procedure has no measured support.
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
