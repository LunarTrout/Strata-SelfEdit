"""Append structural-task inertness and cancelling cost shifts to the document (idempotent).

Usage:  python tools/append-structural-inertness.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Структурные задачи инертны при +20, а их cost-сдвиги cancel'ятся"

SECTION = f"""{MARKER}

| задача при α=+20 | пары | вердикты | base/cand failures | differences |
|---|---|---|---|---|
| `hyperbaton-0` | 8 | 8 tie | 0 / 0 | **+162** ± 262 |
| `dyck_languages-0` | 6 | 6 tie | 0 / 0 | **−188** ± 74 |
| `linguini-0` (flaky, 75% base fail) | 12 | 7 win / 0 loss | 11 / 4 | −1207 ± 947 |

**Чтение.** Инертность вердиктов повторяется на двух STRUCTURED задачах → damage специфичен для orientation work
(mirrored-board assertions), а не «структурного рассуждения» вообще. Cost-сдвиги противоположны по знаку и
cancel'ятся → нет consistent efficiency change при этой дозе. Выигрышки linguini остаются артефактом flakiness
(см. guard-правило: base failure 75%).

Инструменты: `tools/summarise-tagged-runs.py`, `tools/count-failures-per-side.py`, `tools/per-dose-savings.py`.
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
