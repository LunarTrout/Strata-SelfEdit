"""Append the Wilson interval to the experience document (idempotent).

Usage:  python tools/append-wilson.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Wilson CI для pooled rate: 0.457 → [0.322, 0.598]"

SECTION = f"""{MARKER}

Pooled damage rate на orientation-кейсе при α=+20: **21 losses из 46 пар** → rate **0.457**, Wilson 95% CI
**[0.322, 0.598]** (шире normal approx, валиден при малых counts). Интервал исключает около нуля → harm нельзя
dismiss как noise; binomial tail против rate 1/16 остаётся **7.7e-14**.

Практическое следствие: цитировать Wilson bounds вместе с rate, а не только точечную оценку. Инструмент: расчёт
Wilson inline (scipy NormalDist.inv_cdf(0.975)).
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
