"""Append the per-side failure table and its retraction to the experience document (idempotent).

Usage:  python tools/append-per-side-table.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Failures по сторонам: правка даёт ~6× больше сбоев, чем base (и retraction про drift)"

SECTION = f"""{MARKER}

| batch | пар | base fails | candidate fails |
|---|---|---|---|
| +20 batch 1 | 16 | 1 | **10** |
| +20 batch 2 | 16 | 2 | **9** |
| −20 | 16 | 5 | 3 |
| −8 | 16 | 1 | 2 |
| sorting +20 | 16 | 0 | 3 |

Dedicated baseline без адаптера (`959294f7`): **16/16 pass** → base failure rate сегодня ≈ 0.

**Retraction.** Прежнее утверждение «7 base legs упали» было артефактом сложения обеих сторон; корректный счёт —
`tools/count-failures-per-side.py`. Итог: при положительной дозе правка даёт ~6× больше сбоев, чем base, и claim о
нестабильности кейса снят. Инструменты: `tools/count-failures-per-side.py`, `tools/binomial-check-for-losses.py`.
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
