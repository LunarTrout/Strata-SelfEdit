"""Append the measured flakiness that justifies the guard rule (idempotent).

Usage:  python tools/append-guard-rule-quantified.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Guard-правило с числом: linguini fail'ит 75% без правки"

SECTION = f"""{MARKER}

**Замер.** Unedited baseline `86e41598` (четыре fresh ноги, без адаптера): **1 pass / 3 fail** → base failure rate
**75%**. Независимая оценка из paired batch'ов — 11 failures из 16 ног (69%) → два замера согласны. Completions
разбросаны 1 411–6 977 токенов.

**Правило с основанием.** Wins на таком кейсе не могут означать улучшение, потому что задача сама редко succeeds;
поэтому surfaces для поиска gains надо исключать по измеренному base failure rate, а не по «красивым» вердиктам.
Инструменты: `tools/walls-used-per-case.py`, `tools/summarise-tagged-runs.py`.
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
