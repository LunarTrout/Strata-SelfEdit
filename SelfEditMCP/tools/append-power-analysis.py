"""Append the token and verdict power analyses, refusing to duplicate.

Usage:  python tools/append-power-analysis.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Потолок мощности: что вообще можно отличить на этом чекпойнте"

ADDENDUM = MARKER + """

**Токены.** `regression-2048-move-ws`: n=42 ног, mean 15924, **sd 10205**, range 320–48000 → pair-difference σ ≈ **14432**. Наблюдаемые Δ: −1214 (α=−20) = **0.08σ**; −53 = **0.004σ**. Для 1.96σ нужно ~**543** пар/руку, для Δ=53 — ~**285 000**. Вывод: tie значит «эффект ниже ~14k токенов невидим», а не «эффекта нет».

**Вердикты.** Чтобы отличить падение pass-rate на 20 пунктов при power 0.8: ~**93** пары/руку от base 0.70 и ~**49** от base 0.95; 30 пунктов → 42/27; 40 → 23/17. Шесть pairings (два unrepeated win) лежат far ниже порогов.

Итог для метода: на этом чекпойнте доступны только descriptive утверждения (что проходит надёжно и что правки не делают); ни токены, ни вердикты не дают power для одиночных сравнений ранг-1 правок.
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
