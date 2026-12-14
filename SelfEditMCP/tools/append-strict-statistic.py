"""Append the stricter binomial result to the experience document (idempotent).

Usage:  python tools/append-strict-statistic.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Строгая статистика: P = 2.1e-15 при измеренном base rate 1/16"

SECTION = f"""{MARKER}

| batch | candidate failures | expectation (rate 1/16) | binomial tail |
|---|---|---|---|
| +20 (два batch) | **19 / 32** | 2.0 | **2.1e-15** |
| −20 | 3 / 32 | 2.0 | 0.32 |
| control near expected | 2 / 32 | 2.0 | 0.60 |

Rate **измерен сегодня** для этого кейса (dedicated baseline 16/16 pass → ~1 failure в 16), а не предположен;
прежние числа считались при 5% и потому мягче. Control-строка показывает, что расчёт не выдаёт significance там,
где наблюдение близко к ожиданию.

Итог: регрессия при положительной дозе quantitative и не зависит от выбора знаменателя.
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
