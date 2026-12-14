"""Append the retracted gain and its explanation to the experience document (idempotent).

Usage:  python tools/append-gain-retracted.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Gain отозван: linguini-выигрышки — variance нестабильного кейса, не улучшение"

SECTION = f"""{MARKER}

| задача при α=+20 | пары | вердикты | base/cand failures |
|---|---|---|---|
| `linguini-0` (batch 1 + репликация) | 12 | **7 win / 0 loss / 5 tie** | 11 / 4 |
| `hyperbaton-0` (невиданный, надёжный) | 8 | **8 tie / 0 loss** | 0 / 0 |

Sign test на linguini давал P = 0.0078 — но выигрышки возможны только там, где base падает часто; на стабильной
задаче выигрывать нечего и правка ведёт себя обычно инертно. Значит сигнал объясняется variance, а не лучшими
решениями → **кандидат на улучшение отозван**.

Практическое правило: gain нужно искать только на кейсах с измеренным низким base failure rate, иначе wins — артефакт.
Инструменты: `tools/count-failures-per-side.py`, `tools/summarise-tagged-runs.py`.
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
