"""Append the refined mechanism note to the experience document (idempotent).

Usage:  python tools/append-mechanism-refined.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Механизм уточнён: ordered-структура ломается двумя разными surface-ошибками"

SECTION = f"""{MARKER}

| family | surface-ошибка | evidence |
|---|---|---|
| coding (`2048-move`) | mirrored board orientation | 7–8 identical assertions per batch (jaccard 0.17 между batch'ами) |
| ordering (`time_arithmetic-0`) | неверная последовательность | все 13 failing legs: `must contain '[bob, emma, jason]'` |

Обе — ошибки обработки **sequences**, но разными формами → общий cause (ordered structure), не один баг. Прежний
claim «single repeated defect» applies только к coding. Практическое: при поиске damage смотреть и на geometry,
и на ordering-вывод (строка списка), иначе механизм не seeing'ен целиком.
Инструменты: `tools/classify-failure-kinds.py`, `tools/overlap-failure-signatures.py`.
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
