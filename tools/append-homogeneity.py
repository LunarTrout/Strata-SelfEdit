"""Append the heterogeneity checks to the experience document (idempotent).

Usage:  python tools/append-homogeneity.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Валидация pooling: χ²=0.500 между batch'ами, sign contrast p=2.6e-4"

SECTION = f"""{MARKER}

| тест | данные | результат |
|---|---|---|
| однородность batch'ов (+20) | 9/7, 8/8, 7/9 (loss/pass из 16) | χ² **0.500**, dof 2, p **0.78** |
| +20 против отрицательных доз | 19/13 против 4/28 | χ² **13.30**, p **2.6e-4** |

Вывод: pooled rate **0.500** не прячет противоположные batch'и — они согласны, и contrast со знаком значим. Значит
summary описывает реальное поведение правки, а не усреднение disagreement. Расчёт — scipy chi2_contingency по
verdicts из `pairs.partial.json`.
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
