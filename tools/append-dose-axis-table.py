"""Append the measured dose axis to the experience document (idempotent).

Usage:  python tools/append-dose-axis-table.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Дозовая ось на prompt-кейсе: harm несёт знак, не величину"

SECTION = f"""{MARKER}

| доза | adapter | пары | вердикты | differences (mean ± SE) |
|---|---|---|---|---|
| **+20** | `c50c90fe` | 32 | **17 loss / 1 win / 12 tie / 2 both_failed** | −146 ± 38 (−3.9σ) |
| **−8** | `2eb2f4c1` | 16 | 2 loss / 1 win / 13 tie | **+133 ± 51** (2.6σ) |
| **−20** | `b3fbfaa6` | 16 | 2 win / 2 loss / 12 tie | +71 ± 44 |

Кейс `regression-2048-move` (prompt, ceiling 2200), legs ~9 с; baseline без адаптера pass'ил 4/4 (`0df30191`).

**Чтение оси.** Вред привязан к **знаку** shift'а: положительная максимальная доза ломает вердикты (17 из 32),
отрицательные — нет, хотя и меняют цену измеримо (+133 при −8, +71 при −20). То есть «дешевле/дороже» и
«проходит/не проходит» расходятся: экономия токенов у +20 acompañается потерей тестов.

**Практическое следствие.** Nothing to promote (нет выигрыша ни в вердиктах, ни в цене на отрицательных дозах);
`c50c90fe` остаётся только контролем регрессии. Инструменты: `tools/make-core-tagged-manifest.py`,
`tools/summarise-tagged-runs.py`, `tools/per-dose-savings.py`.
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
