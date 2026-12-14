"""Append the spend split to the experience document (idempotent).

Usage:  python tools/append-spend-split.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Split расхода: 83% на frontier legs, все conclusions — из дешёвых пар"

SECTION = f"""{MARKER}

| группа | trials | токены | время |
|---|---|---|---|
| cheap (<3000 tok/нога) | 24 | 570 739 | 55.1 мин |
| expensive | 26 | 2 744 994 | 187.5 мин |

Порог — выбор (при 1500 split становится 16/34), но вывод устойчив: **дешёвые paired-замеры** дали все сегодняшние
conclusions (dose axis, mechanism, retraction), тогда как frontier-прогоны съели ~83% токенов. Планирование: buying
precision через volume на inexpensive кейсах, а не wide reruns. Инструмент: `tools/split-spend-by-leg-cost.py`.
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
