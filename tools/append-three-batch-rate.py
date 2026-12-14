"""Append the three-batch damage rate to the experience document (idempotent).

Usage:  python tools/append-three-batch-rate.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Три batch'а согласны: 21 losses из 46 пар (0.457), P = 7.7e-14"

SECTION = f"""{MARKER}

| batch (`2048-move`, α=+20, ceiling 2200) | losses из 16 |
|---|---|
| `09debfb5` | 9 |
| `a88f0577` | 8 |
| `bdeb282a` | 4 |
| **pooled** | **21 / 46** → rate **0.457**, binomial tail **7.7e-14**, χ²=3.56 (dof 2, p=0.17 → однородны) |

Плюс широкий потолок: 7 losses из 16 при 6000 (P=2.6e-5). Итог: harm sign-specific в ordered-семьях, rate ~0.46
и согласован across batch'ы и ceilings; ни одно alternative объяснение (ceiling/effort/length/brevity) его не
покрывает. Инструменты: `tools/count-failures-per-side.py`, `tools/binomial-check-for-losses.py`.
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
