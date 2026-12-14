"""Append the indistinguishability test to the experience document (idempotent).

Usage:  python tools/append-indistinguishable.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Ordered-семьи неразличимы: χ²=0.000, Fisher OR=1.10 (p=1.0)"

SECTION = f"""{MARKER}

Rates **0.457** (orientation/coding, 21 из 46) против **0.433** (sequencing, 13 из 30) статистически
неразличимы: χ² = 0.000 (p = 1.0), Fisher OR = 1.10 (p = 1.0). Значит один shared cause — **ordered structure
handling**, а не геометрический навык; lexical manipulation остаётся untouched (0 из 19 и 5 из 47 симметрично).

Практическое следствие: safety-оценка правок может использовать любую ordered-задачу (дешёвую `time_arithmetic-0`
или coding `2048-move`) — обе детектируют harm одинаково. Инструменты: scipy chi2_contingency / fisher_exact по
pooled counts.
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
