"""Append the boolean-surface null result to the experience document (idempotent).

Usage:  python tools/append-boolean-null.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Boolean-поверхность: разрешающий замер даёт null"

SECTION = f"""{MARKER}

**Что измерено.** `705c91cc`: четыре verbatim копии `boolean_expressions-0` с тегами против α=−20, потолок 8192 →
все ноги pass на обеих arms (4 comparable пары), differences **−957 / −475 / −207 / +209** токенов, mean **−358**,
sd 423 (~1.7σ от нуля). Ничего не обрезано, кэш не использован (`base_reused 0`).

**Бaseline того же кейса.** `f1629f2f` (адаптер off): 4 fresh pass, completion 6626–6861 → «14/0» не зависит от
накопленного кэша, и spread ~100 токенов делает этот кейс второй дешёвой поверхностью для paired-замеров.

**Вывод.** Правка ранг-1 лежит внутри собственного spread на самой разрешающей поверхности, которая доступна
бесплатно. Повторять этот замер без новых фактов смысла нет: power здесь есть, эффекта нет.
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
