"""Append the era-filtered inventory and the huarong ceiling finding, refusing to duplicate.

Usage:  python tools/append-honest-inventory.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Честный инвентарь pass-ов на текущем чекпойнте"

ADDENDUM = MARKER + """

| кейс | quotable | vacuous | cached |
|---|---|---|---|
| `boolean_expressions-0` | 13 | 0 | 5 |
| `word_sorting-0` | 10 | 0 | 7 |
| `regression-2048-move-ws` | 6 | 0 | 0 |
| `word_sorting-1` | 2 | 0 | 1 |
| `tb-huarong-dao` | 1 | 0 | 0 |
| `web_of_lies-0` / `-1` | 1 / 1 | 0 | 4 / 0 |

Итого **34 quotable прохода в 7 кейсах, ноль вакуумных** (фильтр: рантайм `382dc046`, не кэшированные, непустой grader detail). Все Terminal-Bench кейсы исчезли — их проходы несут пустой detail и пришли с раннего чекпойнта; переоценка текущим кодом: 157 ног → 54 выжили, 97 развалились, 6 ошибок.

`tb-huarong-dao` при потолке 24000 даёт clean pass 7670, clean fail 12321 и два invalid на 23989/23997 (на 11 и 3 токена короче лимита) → его бюджет sits ровно там, куда кейс приходит, поэтому замеры на этом потолке невалидны; при 32000 — clean fail 26393 с остатком. Итог: 1 pass / 2 usable fail, не поверхность.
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
