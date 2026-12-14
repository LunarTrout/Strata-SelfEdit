"""Append the defect-mix refinement to the experience document (idempotent).

Usage:  python tools/append-defect-mix.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Уточнение: harm при +20 — смесь одного orientation-сдвига и индивидуальных ошибок"

SECTION = f"""{MARKER}

**Замер.** Два batch'а положительной дозы дают 3 и 4 distinct failure signatures; **1 общий** (right move →
mirrored board), jaccard **0.17**. Control (batch против себя) даёт 1.00 → нормализация корректна (temp-пути
`selfedit-case-*` и абсолютные пути к `test_answer.py` вырезаются; без этого overlap был ложно 0).

**Вывод.** Повторяющийся сбой существует, но покрывает лишь часть потерь — остальные failures индивидуальны. Значит
правка не «ломает один инвариант», а смещает распределение ответов; вывод о вреде остаётся (P = 2.1e-15), но его
механическая формулировка слабее, чем «единственный баг». Инструмент: `tools/overlap-failure-signatures.py`.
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
