"""Append the case exclusion and headroom restriction to the document (idempotent).

Usage:  python tools/append-case-excluded.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Исключение кейсов без headroom: temporal_sequence-0 даёт 0 pass из 6"

SECTION = f"""{MARKER}

`08fcf15c` (baseline, 6 fresh ног, α выключен): **0 pass / 6 fail**, completions 6468–8192 при потолке 8192 →
одна нога уперлась в limit. Значит кейс нельзя использовать для сравнений: нет пространства для улучшения, а
обрезка confounds вердикты (paired run показал base failures 4 из 5 и ноль joint passes).

Ограничение: ordering-проверки только на кейсах с измеренным headroom — `time_arithmetic-0/-1`, coding
`regression-2048-move`, `boolean_expressions-0` (~0.5 base failures). Флэкsy-исключения: `linguini-0` (75%),
`temporal_sequence-0` (100%). Инструменты: baseline-манифест без адаптера; `tools/walls-used-per-case.py`.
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
