"""Append the strengthened sign contrast to the experience document (idempotent).

Usage:  python tools/append-solid-contrast.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Sign-contrast solid на ordering: 18/18 tie при −20 против 13/30 losses при +20"

SECTION = f"""{MARKER}

| сторона (`time_arithmetic-0`) | пары | losses | failures base/cand | cost differences |
|---|---|---|---|---|
| α=−20 (два batch'а) | **18** | 0 | 0 / 0 | −38 ± 12 |
| α=+20 (три batch'а) | **30** | **13** | 0 / 13 | −64 ± 63 |

Обе стороны now несут достаточно наблюдений → разница не sampling; damage принадлежит положительному направлению
specifically. Практическое: отрицательные дозы можно использовать как controls в ordered-задачах; поиск улучшения
не там (нет headroom у base 6/6 pass). Инструменты: `tools/summarise-tagged-runs.py`,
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
