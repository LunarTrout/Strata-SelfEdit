"""Append the per-case channel rule to the experience document (idempotent).

Usage:  python tools/append-channel-rule.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Правило выбора канала: verdicts vs tokens — per case, не вообще"

SECTION = f"""{MARKER}

| кейс | вердиктный канал | cost-канал |
|---|---|---|
| `time_arithmetic-0` | **работает** (5 losses из 18, P=5.7e-4) | unusable (−91 ± 81, выброс −1053) |
| `regression-2048-move` | работает (rate 0.500) | unusable (spread тысячи) |
| `word_sorting-0` / boolean | шумный (base fail'ит иногда) | **работает** (spread ~100–300) |

Правило: измерять вердиктами там, где кейс стабилен по исходу, и токенами там, где stabilна цена. Предположение
«оба канала работают» leads к waste runs. Напоминание: многострочный `python -c` молчит в этой среде → писать tool-файл.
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
