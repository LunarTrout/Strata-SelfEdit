"""Append the consolidated noise table to the experience document (idempotent).

Usage:  python tools/append-noise-consolidation.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Метрология: четыре независимых оценки недетерминизма (logit, state, paired, routing)"

SECTION = f"""{MARKER}

| канал | что измерено | величина шума |
|---|---|---|
| logit (prefill diagnostic) | base vs base, два run'а | max abs delta **5.40 / 6.08** при vocab 248 320 |
| logit (routing circuit) | identity/rollback arms оба `selfedit=off` | max abs delta **7.07 / 4.47** |
| state (capture snapshot) | повтор одного адаптера против смены дозы | relative **0.147** против 0.122 |
| paired-триалы | token differences внутри кейса | sd **13** при surface sd 10205 |

Практические следствия: (1) однопозиционные logit-сравнения не отделяют правки → скрининг только через paired-ноги;
(2) state-geometry годится лишь как порядок величины (alignment 0.006–0.042); (3) минимальный разрешимый paired-эффект
≈30 токенов, а «2 wins из 18» имеет P≈0.23 при null-flip 5% → gain требует эффекта на порядок выше шума.
Источники замеров: runs `c151b8a8`, `2e485b41`, `7b8622e6`; captures `34d2e5ae`/`f4fa341a`/`9b7ffd58`; журналы
`9ac14c8d…`, `2b3c4ede…`, `bd04ac93…`, `37ddb3dd…`.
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
