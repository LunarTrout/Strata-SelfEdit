"""Append the narrowed ordering claim to the experience document (idempotent).

Usage:  python tools/append-ordering-narrowed.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Сужение: ordering damage instance-specific (held-out sibling 0 losses из 6)"

SECTION = f"""{MARKER}

| кейс (`time_arithmetic`, α=+20) | пары | losses | cost differences |
|---|---|---|---|
| `-0` (виденный редактору) | 30 | **13** | −64 ± 63 |
| `-1` (**held-out**, bbeh23b) | 6 | **0** | −5 ± 8 |

Значит family-level вывод «ordered structure страдает» **не подтверждён на свежем кейсе**: damage в ordering
остётся instance-specific, и общий вывод о вреде опирается теперь на coding (`2048-move`: 21 из 46, rate 0.457
[0.322, 0.598]) и boolean (~0.22, overlap). Правило: перед claim'ом family damage нужен минимум один held-out
кейс той же семьи. Инструменты: `tools/make-sorting-power-manifest.py --source bench/bbeh23b.json`,
`tools/summarise-tagged-runs.py`.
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
