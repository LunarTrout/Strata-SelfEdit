"""Append the batch-dependence correction to the experience document (idempotent).

Usage:  python tools/append-batch-dependent.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Коррекция: «надёжные» кейсы batch-dependent (boolean 3 pass / 3 fail)"

SECTION = f"""{MARKER}

`7360cc6e` (baseline без адаптера, 6 fresh ног): **3 pass / 3 fail**, тогда как ранние sampling'и давали 4/4 и
«14 quotable pass». При этом token-стоимость стабильна: means **6780** и **6790**, sd ~95, difference 10 токенов
(0.15 paired SE).

Вывод: reliability figures считались из favourable batch'ов → вердиктные сравнения требуют volume на **каждой**
поверхности; токенные замеры остаются дешёвыми (spread ~100), поэтому именно они несут сигнал при малом n.
Практическое правило: цитировать и readings, и distinct/failed counts (audit-tool уже есть).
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
