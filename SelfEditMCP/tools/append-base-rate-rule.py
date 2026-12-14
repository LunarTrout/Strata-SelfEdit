"""Append the base-rate rule to the experience document (idempotent).

Usage:  python tools/append-base-rate-rule.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Правило: измерять base rate кейса до использования его в сравнениях"

SECTION = f"""{MARKER}

`temporal_sequence-0` при α=+20: base failures **4 из 5**, candidate 3, **ноль joint passes** → cost не читается,
а 2 wins не значат ничего (guard-правило: wins возможны только там, где base падает часто). Пример цены: 6 пар
потрачено на кейс, который нельзя интерпретировать.

Правило: перед paired-замером прогнать baseline-only 4–6 ног (дешёво на ordering/boolean) и использовать кейс
только при низком измеренном base failure. Это отсекает и flaky-кейсы вроде `linguini-0` (75%) и `temporal_sequence-0`.
Инструменты: `tools/make-sorting-power-manifest.py --copies N` без адаптера = baseline; `tools/walls-used-per-case.py`.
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
