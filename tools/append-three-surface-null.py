"""Append the three-surface null summary to the experience document (idempotent).

Usage:  python tools/append-three-surface-null.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Три поверхности, один null: правка ранг-1 не двигает ни вердикты, ни цену"

SECTION = f"""{MARKER}

| поверхность | пары | вердикты | differences (mean ± sd) |
|---|---|---|---|
| `word_sorting-0` (8192) | 8 | 1 win / 2 loss / 5 tie | 37 ± 41 (оба знака) |
| `boolean_expressions-0` (8192) | 4 | 4 tie, все legs pass | −358 ± 423 (α=−20) |
| `regression-2048-move` (prompt, 2200) | 8 | 1 loss / 7 tie, 0 win | 59 ± 110 |

**Baseline без адаптера:** `boolean_expressions-0` 4/4 fresh pass (6626–6861), `regression-2048-move` 4/4 fresh
pass (832–1176) → reliability claims не зависят от кэша; обе поверхности дешёвы для парных замеров.

**Вывод.** На трёх независимых поверхностях правка `blk.23.attn_output` α ∈ {{−20, +20}} не меняет ни вердикты
значимо, ни цену разрешимо (все mean внутри своих sd). Единственный loss на core-кейсе **не воспроизвёлся** в
репликации (`5f8f4025`: 4 tie). Повторять эти три замера без новых фактов не нужно: каналы исчерпаны.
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
