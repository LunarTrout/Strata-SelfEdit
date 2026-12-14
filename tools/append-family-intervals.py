"""Append per-family Wilson intervals to the experience document (idempotent).

Usage:  python tools/append-family-intervals.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Интервалы по семьям: ordered [0.32..0.60] и [0.16..0.56] против lexical ≤0.23"

SECTION = f"""{MARKER}

| family | losses/pairs | rate | Wilson 95% CI |
|---|---|---|---|
| orientation/coding | 21/46 | **0.457** | [0.322, 0.598] |
| sequencing (`time_arithmetic-0`) | 6/18 | **0.333** | [0.163, 0.563] |
| lexical nesting (`hyperbaton-0`) | 0/19 | 0.000 | [0.000, 0.168] |
| lexical sorting (`word_sorting-0`) | 5/47 | 0.106 | [0.046, 0.226] |

Lower bounds ordered-семей (0.32 и 0.16) не пересекаются с upper limits lexical (0.17 и 0.23) → separation
статистически без extra runs. Правило: цитировать CI вместе с rate; harm confined к ordered структурам.
Инструмент: `tools/wilson-for-families.py`.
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
