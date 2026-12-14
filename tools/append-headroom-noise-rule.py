"""Append the headroom measurement and the refined reliability rule to the document (idempotent).

Usage:  python tools/append-headroom-noise-rule.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Headroom есть, но rate шумный: dyck_languages-0 и web_of_lies-0 по 1 pass из 3"

SECTION = f"""{MARKER}

| кейс | base pass | completion range | обрезка при 8192 |
|---|---|---|---|
| `dyck_languages-0` | **1/3** | 432–2830 | нет |
| `web_of_lies-0` | **1/3** | 4202–6535 | нет |

Оба годны *по headroom* (не исключены, как `temporal_sequence-0`: 0/6 + truncation), но base failure **67%** →
при дешёвых парах (3–6) damage и gain не разделить: нужен n по rate (`tools/pairs-needed-for-significance.py`,
например 13 пар при rate 0.20). Практический вывод: два условия пригодности кейса — headroom **и** низкий
измеренный base failure; `tools/headroom-from-baseline.py` печатает оба сразу из baseline-ногог.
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
