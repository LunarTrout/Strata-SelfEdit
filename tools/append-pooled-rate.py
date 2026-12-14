"""Append the pooled loss rate to the experience document (idempotent).

Usage:  python tools/append-pooled-rate.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Pooled оценка вреда: 0.500 (95% CI 0.359–0.641) по 24 из 48 пар"

SECTION = f"""{MARKER}

Три независимых batch'а на `regression-2048-move` при α=**+20** дают **24 losses из 48 пар** → rate **0.500**,
95% CI **0.359–0.641** (normal approximation). Отрицательные дозы на том же кейсе: 4 losses из 48 и 3 из 32
(≈0.08 и ≈0.09) → разница на порядок.

Это statements размера эффекта, который отдельные counts не дают: harm велик (половина пар), а не marginal.
Инструмент: расчёт в `tools/binomial-check-for-losses.py` (rate/CI по тем же данным).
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
