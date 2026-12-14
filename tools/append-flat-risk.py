"""Append the flat risk profile to the experience document (idempotent).

Usage:  python tools/append-flat-risk.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Risk-профиль плоский below zero: harm только на положительном знаке"

SECTION = f"""{MARKER}

| доза (`time_arithmetic-0`) | пары | вердикты | cost differences |
|---|---|---|---|
| −8 | 6 | 6 tie, 0 failures | −34 ± 18 |
| −20 | 6 | 6 tie, 0 failures | −45 ± 27 |
| **+20** | 18 | **6 losses**, 0 base failures | −130 ± 101 |

**Вывод.** Risk не gradual: below zero NOTHING measurable в вердиктах; damage несёт только положительное
направление. Практическое следствие: большие отрицательные правки остаются пригодными как controls, а search за
улучшением должен смотреть на малые положительные дозы (там риск ещё не manifested) — но с sequencing/oriented
задачами в проверке.

Инструменты: `tools/summarise-tagged-runs.py`, `tools/count-failures-per-side.py`.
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
