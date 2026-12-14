"""Append the length-outcome null to the experience document (idempotent).

Usage:  python tools/append-length-null.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Длина ответа не предсказывает исход: r = -0.011 по 80 ногам"

SECTION = f"""{MARKER}

Пять batch'ов α=+20/-20 на orientation-кейсе дают **80** candidate ног: passing mean **1002** токенов, failing
**1005**; point-biserial **r = −0.011**, p = **0.925**. Значит «короткие ответы» как объяснение вреда снято —
остаются ceiling (7 vs 1 losses), effort (610 vs 626 think) и длина кода (1382–1532 симв.) как измеренные и
отрицательные объяснения; различие лежит в самой корректности.

Инструмент: `tools/correlate-tokens-with-outcome.py`.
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
