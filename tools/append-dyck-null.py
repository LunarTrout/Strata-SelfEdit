"""Append the dyck null result to the experience document (idempotent).

Usage:  python tools/append-dyck-null.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## dyck_languages-0 при α=+20: 1 win / 3 tie / 0 losses — affordable, но uninformative"

SECTION = f"""{MARKER}

`2237ee1b`: base failures 1 из 4 (base pass 3 из 4), candidate failures 0 → damage-сигнала нет, но n=4 не даёт
границ ни в какую сторону; единственный win **не зачитан** (guard-правило: measured base pass 1/3 у baseline-ногой).
Cost-канал тоже не читается: одна joint-pass пара с −529.

Значит «headroom есть» ≠ «кейс информативен»: при base failure ≥ ~60% дешёвые пары (n<8) не разрешают ни harm,
ни gain. Практический вывод: на этом checkpoint канал α=+20 исчерпан по всем измеренным семьям
(coding 0.457 [0.322,0.598]; boolean ambiguous; lexical null; ordering instance-specific; dyck null);
дальше — только captures после перезапуска движка на другом слое.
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
