"""Append the reasoning-effort comparison to the experience document (idempotent).

Usage:  python tools/append-effort-invariance.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Effort инвариантен: candidate think'ит столько же, сколько base"

SECTION = f"""{MARKER}

| batch | base think | candidate think |
|---|---|---|
| +20 (ceiling 2200) | 610 | 626 |
| +20 (ceiling 6000) | 572 | 623 |
| −20 (ceiling 6000) | 520 | 589 |
| −8 | 601 | 469 |

**Вывод.** Candidate не abandons reasoning раньше → потери идут от **содержания** ответа, а не от expended effort.
Это закрывает explanations вида «правка сокращает thinking» и согласуется с наблюдением, что reasoning-поле на
boolean держится constant (6161) независимо от правок.

Поле: `usage.completion_tokens_details.reasoning_tokens` внутри leg'ей `pairs.partial.json`. Инструмент:
`tools/compare-think-tokens-per-side.py`.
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
