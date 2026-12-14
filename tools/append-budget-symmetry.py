"""Append the equal-budget asymmetry to the experience document (idempotent).

Usage:  python tools/append-budget-symmetry.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Равный широкий бюджет: асимметрия сохраняется (−20 → 1 loss, +20 → 7 из 16)"

SECTION = f"""{MARKER}

| доза (ceiling 6000) | пары | вердикты | candidate/base failures | differences |
|---|---|---|---|---|
| −20 | 16 | 1 win / 1 loss / 13 tie / 1 both_failed | 2 / 2 | −24 ± 50 |
| **+20** | 16 | **7 loss / 9 tie** | **7 / 0** | −124 ± 73 |

Знаменатель, взятый от отрицательной стороны (rate 0.125), даёт для положительного count **P = 1.9e-3** → бюджет не
источник вреда; если бы wide space просто делал задачу harder, падали бы обе стороны. Failure text положительной
дозы снова показывает orientation assertions (`assert_right` 3, `assert_up` 1).

Итог: harm устойчив к ceiling и sign-ассиметричен. Инструменты: `tools/count-failures-per-side.py`,
`tools/classify-failure-kinds.py`, `tools/binomial-check-for-losses.py`.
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
