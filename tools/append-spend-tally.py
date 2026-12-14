"""Append the session spend tally to the experience document (idempotent).

Usage:  python tools/append-spend-tally.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Расход сессии: 50 триалов, 3.32M токенов, 242.6 мин"

SECTION = f"""{MARKER}

За последние шесть часов: **50** завершённых триалов, **3 315 733** токенов, **242.6** минут wall-clock. Основная
доля — frontier legs (тысячи токенов каждая); cheap paired runs стоят <10 s на ногу (orientation ~9 с, boolean ~60 с).

Следствие: бюджет дальнейших замеров ограничен без перезапуска движка; планировать надо дешёвые пары, а не широкие
frontier-прогоны. Инструмент: `tools/today-spend.py`.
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
