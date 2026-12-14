"""Append the volume-tested family map to the experience document (idempotent).

Usage:  python tools/append-final-map-volume.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Family map при удвоенном объёме: lexical nesting 0 из 19 пар"

SECTION = f"""{MARKER}

| семья (α=+20) | пары | losses | заметка |
|---|---|---|---|
| orientation/coding | 48 | **24** | rate 0.500, p=2.6e-4 |
| sequencing (`time_arithmetic-0`) | 18 | **6** | P=5.7e-4; −8/−20 → 0 failures |
| lexical nesting (`hyperbaton-0`) | **19** | **0** | удвоено с 8; cost −138 ± 66 |
| lexical sorting | 16 | 3 | P=0.043 |

Вывод: harm confined к задачам, вычисляющим direction или sequence; lexical manipulation insensitive даже при
удвоенном объёме → family map завершена и проверена на power. Инструменты: `tools/count-failures-per-side.py`,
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
