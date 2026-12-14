"""Append the task dependence of the harm to the experience document (idempotent).

Usage:  python tools/append-task-dependence.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Harm task-specific: spatial задачи страдают, lexical почти нет"

SECTION = f"""{MARKER}

| кейс при α=+20 | пары | вердикты | token differences | failures |
|---|---|---|---|---|
| `regression-2048-move` (coding, spatial) | 32 | **17 loss / 1 win / 12 tie** | −146 ± 38 | repeated mirrored-board assertions |
| `word_sorting-0` (lexical) | 16 | 3 loss / 13 tie | 24 ± 61 (null) | assorted, без orientation-повтора |

**Чтение.** Вред концентрируется там, где вычисляется направление, → это **не general degradation**; на lexical
задаче тот же shift leaves cost и вердикты near baseline. Практическое следствие: оценка любых правок должна
weighting'ить direction-sensitive задачи сильнее при поиске damage — иначе harm не увидеть.

**Итог по приёмке.** Выигрыша нет ни на одной поверхности; направление +20 запрещено для spatial-задач
(подтверждённая регрессия), отрицательные дозы инертны по вердиктам. Инструменты: `tools/classify-failure-kinds.py`,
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
