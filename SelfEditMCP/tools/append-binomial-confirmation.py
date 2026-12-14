"""Append the binomial confirmation of the regression to the experience document (idempotent).

Usage:  python tools/append-binomial-confirmation.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Статистическое подтверждение: 17 из 32 при baseline 5% даёт P = 2.1e-14"

SECTION = f"""{MARKER}

| кейс при α=+20 | losses | ожидаемо при rate 0.05 | binomial upper tail |
|---|---|---|---|
| coding (spatial) | **17 / 32** | 1.6 | **2.1e-14** |
| lexical (sorting) | 3 / 16 | 0.8 | 0.043 |
| control near expected | 2 / 32 | 1.6 | 0.48 |

**Контроль корректности.** Строка «control» показывает, что расчёт не выдаёт significance там, где наблюдение
близко к ожиданию → тест ведёт себя как должен.

**Следствие.** Регрессия на spatial-задаче больше не опирается на ratio, который could reflect chance; lexical
count остаётся слабым сигналом. Инструмент: `tools/binomial-check-for-losses.py`.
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
