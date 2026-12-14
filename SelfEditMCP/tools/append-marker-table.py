"""Append the redundancy-marker table across four workspace cases, refusing to duplicate.

Usage:  python tools/append-marker-table.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Маркер identical-перезаписей: значим лишь на части кейсов"

ADDENDUM = MARKER + """

| кейс | n ног | Pearson r | Welch t | p | медианы (≥1 vs 0) |
|---|---|---|---|---|---|
| `regression-2048-move-ws` | 42 | 0.771 | **4.52** | 0.00029 | 23019 vs 10546 |
| `tb-huarong-dao` | 7 | 0.635 | **3.72** | 0.014 | 26393 vs 13813 |
| `tb-regex-log` | 6 | 0.621 | 1.16 | 0.43 | 48000 vs 23982 |
| `tb-dna-assembly` | 19 | −0.172 | −0.68 | 0.51 | 1324 vs 5882 |

Вывод: identical-перезаписи — **наблюдение о цене на части кейсов**, не правило (значимо в 2 из 4; две значимости на малых выборках → fragility). Прежняя строка таблицы поверхности, говорившая «r = 0.987 (n=6)» и «две непересекающиеся полосы», исправлена на n=42 / r=0.771 с указанием пересечения распределений.
"""


def main() -> int:
    text = DOC.read_text(encoding="utf-8")
    if MARKER in text:
        print(f"already present ({len(text.splitlines())} lines); not appending twice")
        return 0
    DOC.write_text(text.rstrip() + "\n\n" + ADDENDUM + "\n", encoding="utf-8")
    after = DOC.read_text(encoding="utf-8")
    print(f"appended; lines now {len(after.splitlines())}, marker count {after.count(MARKER)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
