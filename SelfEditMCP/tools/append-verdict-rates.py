"""Append the artifact-cleaned verdict rates and their power thresholds, refusing to duplicate.

Usage:  python tools/append-verdict-rates.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Ставки pass-rate после исключения артефактов замера"

ADDENDUM = MARKER + """

| кейс | pass / usable | rate | исключено (invalid/error) | пары/руку для падения 0.2 |
|---|---|---|---|---|
| `regression-2048-move-ws` | 28 / 34 | **0.82** | 5 | ~77 |
| `tb-huarong-dao` | 3 / 5 | **0.60** | 2 | ~97 |
| `boolean_expressions-0` | 26 / 28 | 0.93 | 0 | ~55 |
| `word_sorting-0` | 24 / 28 | 0.86 | 0 | ~71 |
| `tb-dna-assembly` | 5 / 19 | 0.26 | 0 | ~52 |

Исключённые вердикты — обрезки у потолка и ошибки грейдеров: они не описывают поведение модели, поэтому их зачёт в провалы занижал надёжность (поверхность: 0.72 → 0.82). Пороги остаются far beyond сегодняшних шести pairings → вердиктные сравнения ранг-1 правок underpowered и без этого.
"""


def main() -> int:
    text = DOC.read_text(encoding="utf-8")
    if MARKER in text:
        print(f"already present ({len(text.splitlines())} lines); not appending twice")
        return 0
    DOC.write_text(text.rstrip() + "\n\n" + ADDENDUM + "\n", encoding="utf-8")
    after = DOC.read_text(encoding="utf-8")
    print(f"appended; lines now {len(after.splitlines())}, marker count {after.count(MARKER)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
