"""Append the retraction of ordering-mechanism claims to the experience document (idempotent).

Usage:  python tools/append-mechanism-retraction.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## RETRACTION: ordering-дефект — incompleteness ответа, не инверсия/перестановка"

SECTION = f"""{MARKER}

**Что снято.** Утверждения «permutation» и «детерминированная инверсия» на `time_arithmetic-0` **отозваны**: они
опирались на извлечение позиций имён из свободного текста, а `substring-order-check.py` не нашёл ни expected,
ни reversed подстроку → метод невалиден.

**Что видно в артефактах.** Ответ candidate (copy-2, copy-5): `**[Bob]**`; та же нога у base:
`**[Bob, Emma, Jason]**`. Значит дефект при α=+20 — **неполный список** (пропущены два имени), а не порядок.
Вывод «ordered structure ломается» остаётся по вердиктам (13 из 30 против 0 из 18), но его формулировка про
перестановку неверна; coding-инверсия board'ов подтверждена отдельно (assertion text).

Урок: механизм надо читать из `content`, а не выводить из grader detail и позиций. Инструменты:
`tools/show-failing-tail.py`, `tools/substring-order-check.py`.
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
