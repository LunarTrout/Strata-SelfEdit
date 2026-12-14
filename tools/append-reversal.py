"""Append the direct reversal evidence to the experience document (idempotent).

Usage:  python tools/append-reversal.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Механизм: инверсия направления (sequences и geometry)"

SECTION = f"""{MARKER}

`show-actual-order.py` печатает обе последовательности: produced **jason, emma, bob** против expected
**bob, emma, jason** во всех трёх проверенных failing legs → vocabulary intact, направление перевёрнуто. В coding
(`2048-move`) та же логика выглядит как mirrored board (`right` даёт `[4,0,0,0]` вместо `[0,0,0,4]`).

Значит единый механизм harms при α=+20 — **инверсия направления**, проявляющаяся в разных поверхностях
(порядок списка, ориентация board). Практическое: проверять harm нужно на задачах с direction/sequence выводом,
а «потеря слов» как объяснение снята. Инструменты: `tools/show-actual-order.py`,
`tools/overlap-failure-signatures.py`.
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
