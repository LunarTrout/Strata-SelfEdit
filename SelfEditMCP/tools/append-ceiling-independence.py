"""Append the ceiling-independence result to the experience document (idempotent).

Usage:  python tools/append-ceiling-independence.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Вред не зависит от потолка: 7 из 16 при ceiling 6000, P = 2.6e-5"

SECTION = f"""{MARKER}

| запуск | ceiling | пары | losses | base failures | differences |
|---|---|---|---|---|---|
| `09debfb5` + `a88f0577` | 2200 | 32 | **17** | 1, 2 | −146 ± 38 |
| `d5b8e77f` | **6000** | 16 | **7** | 0 | −124 ± 73 (P = 2.6e-5) |

**Вывод.** Потери сохраняются при почти утроенном room на ногу → shift damaging'ит решение задачи, а не укорачивает
попытку (truncation-объяснение снято). Совокупно spatial: 24 losses из 48 пар across два ceilings. Инструменты:
`tools/count-failures-per-side.py`, `tools/binomial-check-for-losses.py`.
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
