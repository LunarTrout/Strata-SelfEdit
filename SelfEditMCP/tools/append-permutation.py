"""Append the permutation finding to the experience document (idempotent).

Usage:  python tools/append-permutation.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Ordering-defect — перестановка, не пропуск (13/13 present_but_order_or_format)"

SECTION = f"""{MARKER}

`characterise-ordering-errors.py` по трём batch'ам: все **13** failing candidate ног содержат ожидаемые имена,
но нарушен порядок/формат → ни одного omission. Значит damage на ordered-задачах **переставляет правильные
элементы**, parallels mirrored boards в coding (`2048-move`) → эффект на ordering operations, а не на generation
quality (vocabulary intact).

Практическое: при анализе harm смотреть на permuations, а не на «потерю слов»; это сужает поиск механизма.
Инструмент: `tools/characterise-ordering-errors.py` (console cp1251 ломает print non-ascii → ascii_safe нужен).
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
