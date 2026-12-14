"""Append the side-wise shortfall evidence to the experience document (idempotent).

Usage:  python tools/append-side-shortfall.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Shortfall caused правкой: base 3of3 против candidate 1of3 в каждой из 13 пар"

SECTION = f"""{MARKER}

`shortfall-both-sides.py` по трём batch'ам α=+20 на `time_arithmetic-0`: во всех **13** failing парах base-нога
сохраняет три ожидаемых имени, candidate — одно; исключений нет. В batch'ах отрицательных доз таких пар не
возникает (там ничего не fail'ится).

Значит incomplete answer set — свойство правки, а не кейса или грейдера; это прямая замена отозванным claims
(инверсия/перестановка) и согласуется с вердиктным сигналом (13 из 30 против 0 из 18, P=9.7e-9). Инструмент:
`tools/shortfall-both-sides.py`.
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
