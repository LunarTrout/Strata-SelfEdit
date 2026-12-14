"""Append the bounded ladder version to the experience document (idempotent).

Usage:  python tools/append-ladder-v2.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Лестница v2: все семьи с Wilson CI (boolean 0.222 [0.090, 0.452])"

SECTION = f"""{MARKER}

| семья | losses/pairs | rate | Wilson CI |
|---|---|---|---|
| orientation/coding | 21/46 | 0.457 | [0.322, 0.598] |
| sequencing | **13/30** | 0.433 | [0.274, 0.608] |
| boolean | 4/18 | **0.222** | **[0.090, 0.452]** |
| lexical nesting | 0/19 | 0.000 | [0, 0.168] |
| lexical sorting | 5/47 | 0.106 | [0.046, 0.226] |

`wilson-for-families.py` обновлён (ранее держал stale 6/18 для sequencing). Верхние bounds lexical (0.168 / 0.226)
не пересекают нижние ordered (0.322 / 0.274) → иерархия damage статистически видна без extra runs; boolean
промежуточен и overlap'ит с обоими. Инструменты: `tools/wilson-for-families.py`, `tools/pairs-needed-for-significance.py`.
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
