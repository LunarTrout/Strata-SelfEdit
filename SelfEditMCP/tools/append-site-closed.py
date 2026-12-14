"""Append the closure of dose search on this intervention site to the document (idempotent).

Usage:  python tools/append-site-closed.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Дозовый поиск закрыт на этом site: dyck +20 даёт 2 wins / 0 losses из 18 (sign test ≈0.5)"

SECTION = f"""{MARKER}

| семья (layer 23, rank-1 весовой edit) | лучший исход |
|---|---|
| coding (`regression-2048-move`) | harm градуирован: +8 0.133 [0.053,0.297] против +20 0.457 [0.322,0.598], endpoint p=0.0054, trend p=0.023 |
| sequencing (`time_arithmetic-0`) | inert (+8: 6 tie, savings −1±46); при cap — instance-specific harm (13/30) |
| **dyck (`dyck_languages-0`)** | **2 wins / 0 losses / 16 tie из 18**, base failures 2 → sign test ≈0.5, cost −178 (кандидат длиннее) |
| lexical (sorting/nesting) | null / симметрично (5 win / 5 loss) |
| efficiency (CAA −8 на sequencing) | +80 токенов, отозван после transfer (word_sorting −23±130 + 1 loss) |

Вывод: на этом hook'е ни знак, ни магнитуда не дают приёмлемого gain; единственное устойчивое — harm при cap-дозе
на ordered-структурах. Путь дальше — другое место вмешательства (factored-слоты/captures на слое 15), которое требует
остановки резидента и перезапуска (`start-l15-p8085.ps1 -Config config-l15-p8083-swift.json`), плюс ресёрч-план
(residual-stream control vectors, strategy-specific steering). Журнал `442342f5…`.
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
