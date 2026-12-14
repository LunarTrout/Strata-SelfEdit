"""Append the completed dose axis and the self-verification finding, refusing to duplicate.

Usage:  python tools/append-dose-axis-result.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Итог дозовой оси ранг-1 (оба знака, максимум)"

ADDENDUM = MARKER + """

Гейт дозы жёсткий: `alpha must be in [-20, 20]` (−64 отвергнуто). Шесть pairings на сегодняшнем файле, все со свежими ногами:

| триал | доза | поверхности | вердикт | Δ (joint/total) |
|---|---|---|---|---|
| `b561d286` | −8 | `regression-2048-move-ws` | tie | −53 / — |
| `0480de25` | −8 | boolean + sorting-0 | 2 tie | +415 |
| `9faa1da9` | −8 | та же пара, base из кэша | 2 tie | +105 |
| `884b04a1` | −8 | та же пара, base свежий | 2 tie | −362 |
| `07390c1e` | **−20** (max) | surface | tie | −1214 |
| `14a34c64` | **+20** | surface @48000 | win, но base исчерпал потолок | 0 / 0 |
| `6d601a1a` | **+20** | surface @60000 | win (base: `AssertionError`, перевёрнутое слияние) | 0 / 0 |
| `a14ff9a5` | **+20** | surface @60000 | **tie** → win не воспроизвёлся | −1948 / −30968 |

Вывод: инертность держится приmaximum разрешённого смещения в **обоих** знаках; единственный win записал вариабельность (базовая нога дала `[[0,0,4,2]]` вместо `[[0,0,2,4]]`). Побочная находка: **самописанная верификация может закодировать тот же баг**, что и реализация — base репортIt «all checks passed» своим `check.py`, agreements с ошибкой, и упал лишь на независимом оракуле. Значит «проверено моделью» слабее независимого грейдера.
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
