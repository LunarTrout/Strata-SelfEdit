"""Append the retracted lexical harm to the experience document (idempotent).

Usage:  python tools/append-lexical-retracted.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Lexical-harm отозван: word_sorting-0 даёт 4 win / 4 loss при +20"

SECTION = f"""{MARKER}

| семья (α=+20) | пары | вердикты | вывод |
|---|---|---|---|
| orientation/coding | 48 | **24 losses**, rate 0.500, p=2.6e-4 | harm |
| sequencing (`time_arithmetic-0`) | 18 | **6 losses**, P=5.7e-4 | harm |
| lexical nesting (`hyperbaton-0`) | 19 | 0 losses | insensitive |
| lexical sorting (`word_sorting-0`) | **31** | **4 win / 4 loss**, base failures 5 | симметрично → harm отозван |

**Коррекция.** Прежние «3 losses из 16» были шумом нестабильного кейса (base fail'ит иногда). Map теперь: harm
confined к ordered-структурам; lexical семьи симметричны/inert. Инструменты: `tools/summarise-tagged-runs.py`,
`tools/count-failures-per-side.py`.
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
