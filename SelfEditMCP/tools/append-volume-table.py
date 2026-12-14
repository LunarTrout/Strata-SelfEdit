"""Append the required-volume table to the experience document (idempotent).

Usage:  python tools/append-volume-table.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Required volume: 4 пары для rate 0.43, 13 для 0.20, 31 для 0.15 (baseline 1/16)"

SECTION = f"""{MARKER}

| ожидаемый rate | пары для P<0.05 | comment |
|---|---|---|
| 0.43 | **4** | крупные эффекты детектируются дёшево |
| 0.20 | 13 | |
| 0.15 | 31 | малые эффекты требуют volume |

Это объясняет, почему coding кейс показал damage за один batch, а lexical задачам пришлось удваивать. Практическое
правило: планировать число пар по ожидаемому размеру эффекта (инструмент `tools/pairs-needed-for-significance.py`),
а не брать фиксированный n.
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
