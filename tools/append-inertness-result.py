"""Append the measured inertness of a freshly fitted rank-one direction, refusing to duplicate.

Usage:  python tools/append-inertness-result.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Ранг-1 направление, подогнанное на текущем файле: измеренно инертно"

ADDENDUM = MARKER + """

Адаптер `2eb2f4c1f92bbbb2e5b89452` (слой 23, α=−8, difference_norm 2.145) построен из двух наборов зондов на РЕЗИДЕНТНОМ файле — гейт файловой идентичности его не отверг, в отличие от адаптеров до подмены. Четыре pairings, все со свежими base-ногами:

| триал | поверхности | вердикт | Δ токенов |
|---|---|---|---|
| `b561d286` | `regression-2048-move-ws` | tie (both passed) | −53 |
| `0480de25` | `boolean_expressions-0`, `word_sorting-0` | 2 tie | +415 |
| `9faa1da9` | та же пара, но base из кэша | 2 tie | +105 |
| `884b04a1` | та же пара, base перегенерирован | 2 tie | −362 |

Reasoning идентичен base и candidate там, где оно pinned (`boolean` 6161/6161; `word_sorting-0` 458/455) → правка не сдвинула ни вердикты, ни длину thinking. Вывод: ранг-1 в `blk.23.attn_output` на этом чекпойнте не даёт ни улучшения, ни вреда измеримо; новые весовые утверждения требуют captures другого слоя, то есть перезапуска движка.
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
