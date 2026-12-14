"""Append the side-wise failure families to the experience document (idempotent).

Usage:  python tools/append-failure-families.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Failure families различны: base — up-merge, правка при +20 — right-mirroring"

SECTION = f"""{MARKER}

| сторона | assertion kind | batch'ы |
|---|---|---|
| base (unedited / −20) | **up**-merge | 1, 2, 0 (+ right/up в negative-wide) |
| candidate (+20) | **right**-mirroring | доминирует (8 и 6 из 10–11 failures) |

Вывод: intrinsic flakiness кейса (up-merge) **не тот дефект**, который вводит правка → добавленные потери отделены
от.case noise. Это усиливает вывод о вреде (rate 0.500, p=2.6e-4 против отрицательных доз). Извлечение — по
`AssertionError: (\\w+)` в `pairs.partial.json`.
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
