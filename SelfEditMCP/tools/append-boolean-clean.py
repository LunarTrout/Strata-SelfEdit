"""Append the clean-surface result to the experience document (idempotent).

Usage:  python tools/append-boolean-clean.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Clean-поверхность не受损 при +20: boolean 2 win / 3 loss, sign-test 1.0"

SECTION = f"""{MARKER}

`5d295ac6` (α=+20, 6 пар, ceiling 8192): **2 win / 3 loss / 1 tie**; base failures **1** → discordant пар 5,
sign test двусторонне **1.0** → harm не подтверждён. Token differences только из одной joint pass (−423).

Важно для интерпретации: этот кейс раньше pass'ил 4/4 unedited, здесь base fail'ился occasionally → batch variance
существует и на «надёжных» поверхностях, so одиночные вердикты там всё равно слабы. Итоговая map: harm только в
ordered-семьях (orientation rate 0.500, sequencing P=5.7e-4); lexical и clean-поверхности symmetric/inert.
Инструменты: `tools/count-failures-per-side.py`, sign-test расчёт inline.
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
