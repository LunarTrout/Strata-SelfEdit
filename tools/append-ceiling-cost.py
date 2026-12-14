"""Append the ceiling cost finding to the experience document (idempotent).

Usage:  python tools/append-ceiling-cost.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Широкий потолок бесплатен: 9 с/нога при 2200 и 6000"

SECTION = f"""{MARKER}

| ceiling | s/нога | токенов на 16 пар | tok/s |
|---|---|---|---|
| 2200 | 9.0–9.4 | ~37–38k | 128 |
| **6000** | 8.9–9.2 | ~36–37k | 127 |

Legs finishing jauh ниже потолка → extra room не меняет duration. Практическое следствие: бюджетные вопросы
(«стоит ли мерить при широком ceiling?») решаются экспериментом, а не предположением — тест, снявший
truncation-объяснение вреда, стоил столько же, сколько узкий.

Инструмент: `tools/cost-per-tagged-run.py`.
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
