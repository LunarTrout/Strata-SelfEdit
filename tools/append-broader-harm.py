"""Append the broadened harm map to the experience document (idempotent).

Usage:  python tools/append-broader-harm.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Harm шире геометрии: sequencing тоже страдает (P = 4.2e-3)"

SECTION = f"""{MARKER}

| задача при α=+20 | пары | losses | P против rate 1/16 |
|---|---|---|---|
| orientation/coding (`2048-move`) | 48 | **24** | 2.6e-4 |
| `time_arithmetic-0` (sequencing) | 6 | **3** | **4.2e-3** |
| hyperbaton / dyck (lexical nesting) | 14 | 0 | — |
| word_sorting-0 (lexical) | 16 | 3 | 0.043 |

**Коррекция карты.** Harm следует за обработкой **ordered structure**, а не только spatial direction; чисто lexical
nesting остаётся insensitive. Значит оценка правок должна weighting'ить любую sequencing-задачу, иначе harm
не seeing'ен. Инструменты: `tools/count-failures-per-side.py`, `tools/binomial-check-for-losses.py`.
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
