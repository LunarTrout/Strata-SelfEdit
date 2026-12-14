"""Append the completed family map to the experience document (idempotent).

Usage:  python tools/append-family-map-final.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Итоговая family map: harm sign-specific на обеих ordered-семьях"

SECTION = f"""{MARKER}

| семья | α=−20 | α=+20 | вывод |
|---|---|---|---|
| orientation/coding (`2048-move`) | 4 losses из 48 | **24/48**, rate 0.500, p=2.6e-4 | harm велик |
| sequencing (`time_arithmetic-0`) | 0/6 (cost −45 ± 27) | **6/18**, P=5.7e-4 | harm есть |
| lexical nesting (hyperbaton/dyck) | — | 0/14 | insensitive |
| lexical sorting (`word_sorting-0`) | mixed | 3/16, P=0.043 | слабо |

**Итог.** Damage следует за **знаком** shift'а на обеих ordered-семьях (не magnitude, не any shift generally);
lexical nesting инертен → safety-оценка обязана включать обе ordered families, иначе harm не seeing'ен.
Инструменты: `tools/count-failures-per-side.py`, `tools/binomial-check-for-losses.py`,
`tools/aggregate-tagged-trials.py`.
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
