"""Append the unresolved boolean status to the experience document (idempotent).

Usage:  python tools/append-boolean-unclassified.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Boolean не присваивается: CI перекрывает обе соседние группы"

SECTION = f"""{MARKER}

| subset (α=+20) | losses/pairs | rate | Wilson CI |
|---|---|---|---|
| boolean +20 only | 3/8 | 0.375 | [0.137, 0.694] |
| boolean все дозы | 4/18 | 0.222 | [0.090, 0.452] |
| ordered families | 34/76 | 0.447 | [0.341, 0.559] |

Новый batch `7b1b5897`: **6 tie, 0 failures** с обеих сторон → верхняя граница boolean перекрывает нижние границы
ordered, нижняя касается lexical limits → семья **не присваивается** ни к damage, ни к safe без much больше пар
(нужно ~30+, при ~60 с/нога это ~30 мин). Практическое: не тратить бюджет на разрешение этой семьи сегодня;
priorитет — captures после перезапуска движка на другом слое. Инструмент: `tools/boolean-ladder-intervals.py`.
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
