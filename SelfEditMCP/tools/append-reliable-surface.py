"""Append the validated reliable surface to the experience document (idempotent).

Usage:  python tools/append-reliable-surface.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"
MARKER = "## Надёжная дешёвая поверхность для gain-search: time_arithmetic-0 (6/6 pass)"

SECTION = f"""{MARKER}

`9aa001e6` (baseline без адаптера): **6/6 pass**, completion 846–1993 (median 958) → headroom есть, variance мала;
paired batch'ы никогда не видели его base fail'иться. Контраст: `linguini-0` fail'ил 3 из 4 unedited readings
(base failure 75%) и manufactured wins.

Правило: gain-search надо вести на кейсах с низким измеренным base failure rate (`time_arithmetic-0`,
`hyperbaton-0`, `boolean_expressions-0`), а не на flaky — иначе wins = variance (см. retraction). Инструменты:
`tools/make-sorting-power-manifest.py --case ... --source bench/bbeh23.json`.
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
