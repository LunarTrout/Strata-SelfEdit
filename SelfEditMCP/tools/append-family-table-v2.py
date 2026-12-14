"""Append the updated family table with narrowed sequencing bounds (idempotent).

Usage:  python tools/append-family-table-v2.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Family table v2: sequencing 13/30 (0.433, CI [0.274, 0.608], P=9.7e-9)"

SECTION = f"""{MARKER}

| family | losses/pairs | rate | Wilson CI | P |
|---|---|---|---|---|
| orientation/coding | 21/46 | 0.457 | [0.322, 0.598] | 7.7e-14 |
| **sequencing** | **13/30** | **0.433** | **[0.274, 0.608]** | **9.7e-9** |
| lexical nesting | 0/19 | 0.000 | [0, 0.168] | — |
| lexical sorting | 5/47 | 0.106 | [0.046, 0.226] | — |

Обе ordered-семьи now на уровне ~0.44 → harm не про geometry specifically, а про ordered structure generally;
base failures в sequencing = 0 → это не кейсовый шум. Инструменты: `tools/wilson-for-families.py`,
`tools/binomial-check-for-losses.py`.
"""


def main() -> int:
    text = DOC.read_text(encoding="utf-8")
    if MARKER in text:
        print("already present, nothing appended")
        return 0
    DOC.write_text(text.rstrip("\n") + "\n\n" + SECTION, encoding="utf-8")
    print(f"appended {len(SECTION)} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
