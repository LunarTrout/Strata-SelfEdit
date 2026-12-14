"""Append the ladder of family damage levels to the experience document (idempotent).

Usage:  python tools/append-family-ladder.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Лестница вреда по семьям при α=+20: 0.46 → 0.43 → ~0.22 → 0.00"

SECTION = f"""{MARKER}

| семья | пары | losses | rate | Wilson CI |
|---|---|---|---|---|
| orientation/coding (`2048-move`) | 46 | 21 | **0.457** | [0.322, 0.598] |
| sequencing (`time_arithmetic-0`) | 30 | 13 | **0.433** | [0.274, 0.608] |
| boolean (`boolean_expressions-0`) | 18 | 4 (+2 wins) | **~0.22** | — |
| lexical nesting (hyperbaton/dyck) | 19 | 0 | 0.000 | [0, 0.168] |

Cost-канал null везде (spread сотни при ordered, ~100–450 при boolean) → вердикты несут весь сигнал.
Практическое: safety-оценка правок обязана включать coding **и** sequencing (детекция за 4 пары при таком rate);
boolean даёт промежуточный сигнал; lexical nesting insensitive. Инструменты: `tools/wilson-for-families.py`,
`tools/summarise-tagged-runs.py`.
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
