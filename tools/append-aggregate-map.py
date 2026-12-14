"""Append the aggregated run map to the experience document (idempotent).

Usage:  python tools/append-aggregate-map.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Агрегированная карта: 34 tag-триала по дозе и типу задачи"

SECTION = f"""{MARKER}

| доза | family | что видно |
|---|---|---|
| **+20** | orientation/coding | тяжёлые потери: строки с **7, 8, 9 losses из 16 пар** |
| +20 | structural/lexical | все ties (8 и 6 пар), failures 0 с обеих сторон |
| +20 | sorting (flaky linguini) | 7 win / 0 loss при base failure 75% → артефакт |
| −20 / −8 | orientation, sorting/boolean | mixed малые counts, cost-сдвиги до ±150 |

**Правило выбора поверхностей.** Риск концентрирован в задачах, вычисляющих направление; structural задачи
инертны, а flaky кейсы дают ложные wins. Инструмент: `tools/aggregate-tagged-trials.py` (case берётся из `pairs`).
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
