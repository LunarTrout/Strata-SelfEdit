"""Append the efficiency retraction and its transfer rule to the document (idempotent).

Usage:  python tools/append-efficiency-retracted.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Efficiency-сигнал отозван: sequencing +80 (3.3σ) не перенёсся на word_sorting (−23, 1 loss)"

SECTION = f"""{MARKER}

| семья (CAA −8, direction из дословных зондов) | savings mean ± sd | вердикты |
|---|---|---|
| `time_arithmetic-0` (18 пар, 2 batch'а) | **+80 ± 102** (3.3σ) | 18 tie, base failures 0 |
| `regression-2048-move` (6 пар) | −212 ± 212 | 0 loss, 5 tie |
| `word_sorting-0` (8 пар) | **−23 ± 130** (−0.5σ) | **1 loss** при base failures 0 |

Вывод: «правка −8 экономит ~10% токенов» — **family-local наблюдение**, не улучшение; capability не изменилась
(вердикты нейтральны там, где measurable). Правило, повторно оплаченное: сигнал обязан пройти transfer на семью,
которую редактор не видел, иначе он записывается как наблюдение (так же отозваны linguini wins и lexical harm).
Инструменты: `tools/pair-token-table.py` (per-pair значения), `tools/summarise-tagged-runs.py`; журналы
`a540fe78…`, `89cde92a…`, `1d131595…`.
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
