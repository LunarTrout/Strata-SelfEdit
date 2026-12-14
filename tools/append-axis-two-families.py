"""Append the cross-family dose axis to the experience document (idempotent).

Usage:  python tools/append-axis-two-families.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Сводная ось по обеим семьям задач: эффект только на положительном extreme"

SECTION = f"""{MARKER}

| семья | α=−8 | α=−20 | α=+20 |
|---|---|---|---|
| lexical (`word_sorting-0`, 16 пар) | 16 tie, 0 failures, cost −54 ± 35 | — | **3 loss / 13 tie** |
| spatial (`regression-2048-move`, 16/32 пары) | 2 fail / 16, cost +133 ± 51 | 3 fail / 32, cost null | **17 loss / 32**, P = 2.1e-15 |

**Чтение.** Отрицательные дозы не damaging'ят вердикты ни на одной семье (единственное движение — цена на spatial);
harm существует только на положительном extreme и сильнее там, где вычисляется направление. Base failure rate
измерен сегодня (16/16 pass), so знаменатель для binomial не предположен.

Практическое следствие: оценка правок должна включать минимум одну direction-sensitive задачу — lexical-only
прогон покажет лишь слабый сигнал (3 из 16).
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
