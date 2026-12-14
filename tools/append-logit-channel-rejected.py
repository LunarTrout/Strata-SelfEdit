"""Append the logit-channel rejection to the experience document (idempotent).

Usage:  python tools/append-logit-channel-rejected.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Logit-канал отвергнут: base-vs-base шум (5.40 / 6.08) сравним с эффектом правки (6.52 / 10.35)"

SECTION = f"""{MARKER}

| diagnostic run (position 190, одинаковые токены, vocab 248 320) | base vs base max abs delta | patch vs base |
|---|---|---|
| `c151b8a8` | 5.40 | 6.52 |
| `2e485b41` | **6.08** | **10.35** |

Оба run'а: ни одна пара не bitwise equal, `changed_values` = 248 320 везде → **недетерминизм префилла**, и величина
«эффекта» правки лежит внутри шума. Вывод: однопозиционные logit-дельты не годятся для скрининга правок;
надёжный канал — paired-триалы с fresh legs (`measurement_tag`, cached_base 0).

Что остаётся рабочим: capture-канал для alignment-замеров (positions 194/195/196 → |cos| 0.007–0.042, рост вдоль
генерации) и `probe_activations` для CAA-направлений. Журналы: `9ac14c8d…`, `1db11de7…`, `2b3c4ede…`.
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
