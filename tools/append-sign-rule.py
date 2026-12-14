"""Append the sign rule and cost invariance to the experience document (idempotent).

Usage:  python tools/append-sign-rule.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Harm знаково-специфичен на измеренном direction'е (+8: 3/18, −8: 0/6); cost-канал инвариантен"

SECTION = f"""{MARKER}

| CAA direction (дословные зонды, layer 23) | losses/pairs | rate | differences mean ± sd |
|---|---|---|---|
| **−8** (`8d5f9b39…`) | 0/6 | 0.000 | −212 ± 212 |
| **+8** (`75415a12…`, 2 batch'а) | 3/18 | 0.167 | −244 ± 461 |

Разница cost-средних ≈ 0.25σ → токены **не несут** directional информации; вред привязан к знаку сдвига вдоль оси
«решено минус не решено», а не к величине. Практическое: «убрать найденный компонент» безопаснее, чем «усилить»;
это объясняет инертность прежних отрицательных hand-доз (−8/−20 чисты, +20 вредит 0.457).

Метрология: `tools/sign-cost-comparison.py` **unreliable** (противоположный знак и иное число пар на тех же триалах)
→ цитировать только `summarise-tagged-runs.py` и `per-dose-savings.py`. Causality подтверждена во всех batch'ах
(adapter proof на candidate ногах, base = off). Журналы: `071d20e3…`, `1b13c7ff…`.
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
