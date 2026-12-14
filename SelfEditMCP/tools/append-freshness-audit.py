"""Append the freshness audit to the experience document (idempotent).

Usage:  python tools/append-freshness-audit.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Аудит независимости: сколько «проходов» были повторными observations"

SECTION = f"""{MARKER}

| кейс | passing/tied ноги | триалов | distinct | повторы |
|---|---|---|---|---|
| `boolean_expressions-0` | 45 | 30 | 36 | **9** |
| `word_sorting-0` | 47 | 32 | 31 | **16** |

**Правило.** Любая reliability-цитата называет **оба** числа (readings и distinct), иначе счёт читается как
доказательство стабильности, когда до трети — reuse. Freshness-фильтр обязателен и для выбора поверхностей:
`tb-movie-helper` имеет distinct/legs **0.22**, state-step семья 0.29–0.42 → их «узкий» sd был кэшем; genuinely
варьируют boolean 0.75, ws-surface 0.79, sorting 0.62 (их ноги regenerate'ятся при tag-замерах).

Инструменты: `tools/audit-inventory-freshness.py`, `tools/rank-tight-reliable-cases.py` (колонка distinct/legs).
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
