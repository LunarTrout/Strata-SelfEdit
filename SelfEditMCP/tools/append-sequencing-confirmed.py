"""Append the confirmed sequencing harm to the experience document (idempotent).

Usage:  python tools/append-sequencing-confirmed.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Sequencing-harm подтверждён: 6 losses из 18 пар, P = 5.7e-4"

SECTION = f"""{MARKER}

| batch (`time_arithmetic-0`, α=+20) | пары | losses | base failures |
|---|---|---|---|
| `9c2b03d5` | 6 | 3 | 0 |
| `9b151ec9` | 12 | 2 | 0 |
| **pooled** | 18 | **6** | 0 → expectation 1.1, **P = 5.7e-4** |

Damage extends beyond geometry: harm следует за обработкой ordered structure (orientation rate 0.500, p=2.6e-4;
sequencing P=5.7e-4), lexical nesting инертен. Практическое правило: safety-оценка правок обязана включать
sequencing-задачу, иначе второй подтверждённый эффект не seeing'ен. Инструменты: `tools/count-failures-per-side.py`,
`tools/binomial-check-for-losses.py`.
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
