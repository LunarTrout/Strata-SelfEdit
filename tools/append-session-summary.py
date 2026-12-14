"""Append the session-level damage summary to the experience document (idempotent).

Usage:  python tools/append-session-summary.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Итог сессии: 34 losses из 76 пар ordered-семей → 0.447 [0.341, 0.559], P = 3.8e-21"

SECTION = f"""{MARKER}

Pooling coding (21 из 46) и ordering (13 из 30) даёт **34 losses из 76** → rate **0.447**, Wilson CI
**[0.341, 0.559]**, binomial P = **3.8e-21** против baseline 1/16. Это одна цифра размера эффекта для всей сессии:
правка `blk.23.attn_output` α=+20 damaging'ит ~45% пар на ordered-структурах, не меняя ни ceiling, ни effort,
ни длину ответа; lexical семьи (0 из 19 и 5 из 47 симметрично) и cost-каналы остаются null.

Практическое: promotion запрещена (подтверждённая регрессия в обе стороны от нуля), а контроль harm требует любую
ordered-задачу — 4 пары достаточно при таком rate. Инструменты: scipy по pooled counts.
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
