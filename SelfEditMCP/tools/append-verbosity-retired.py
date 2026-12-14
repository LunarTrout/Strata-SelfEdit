"""Append the output-length control to the experience document (idempotent).

Usage:  python tools/append-verbosity-retired.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Три причины сняты: ceiling, effort, длина ответа"

SECTION = f"""{MARKER}

| batch | base симв. | candidate симв. |
|---|---|---|
| +20 (2200) ×2 | 1445 / 1532 | 1466 / 1496 |
| +20 (6000) | 1478 | 1382 |
| −20 (6000) | 1501 | 1427 |
| −8 | 1499 | 1493 |

Объём written кода не зависит от дозы и стороны (1382–1532 симв., medians ≈ means). Вместе с таблицами ceiling
(7 losses при 6000 против 1 у −20) и effort (610 vs 626 think) это значит: **ни одна из трёх правдоподобных
механических причин не accounts для вреда** → смещение лежит в самой корректности ответа.

Инструмент: `tools/compare-content-lengths.py`.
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
