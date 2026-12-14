"""Append the determinism of the reversal to the experience document (idempotent).

Usage:  python tools/append-determinism.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Инверсия детерминирована: 12 из 12 проверенных legs дали jason, emma, bob"

SECTION = f"""{MARKER}

Две партии failing ordering ног (3 + 9 проверенных) дали **одну и ту же** инверсию: produced `jason, emma, bob`
против expected `bob, emma, jason`; совпадений — ноль. Значит defect при α=+20 **детерминирован** для этой задачи,
а не вариативен → механизм можно тестировать напрямую на будущих правках (проверка direction/sequence вывода),
вместо inference из scattered cases.

Практическое: достаточно 2–4 пар на ordering-кейсе, чтобы увидеть инверсию в тексте; вердиктный счёт даёт размер
эффекта (~0.43), а текст даёт механизм. Инструменты: `tools/show-actual-order.py`,
`tools/characterise-ordering-errors.py`.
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
