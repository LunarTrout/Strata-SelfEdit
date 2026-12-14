"""Append the layer thirty five contrast outcome to the experience log.

Why this exists. A fitted projection changed presentation discipline for the worse on one leg while repairing another.

Usage:  python tools/append-l35-format-result.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"

SECTION = """
## Fitted late attention output and format loss

A rank one projection fitted from two matched failure and success decode rows at a late attention site repaired one
compact puzzle and broke another with an executable comparison, saving no tokens where both passed. Comparing their first
divergent actions shows the broken leg emitted a bare grid where the parent emitted a list of grids, which is the
presentation defect measured earlier on untouched examples rather than a reasoning mistake. The fit error was close to
one, so this mechanism only reshuffles outcomes and must be treated as noise until it separates states clearly.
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
