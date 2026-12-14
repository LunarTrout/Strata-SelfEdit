"""Append this branch's fitted candidate record to the handoff document.

Why this exists. The next session needs candidate outcomes and measured ceiling without recomputation.

Usage:  python tools/append-handoff-fitted.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "HANDOFF-NIGHT-2026-12-12.md"

SECTION = """
## Addendum after fitted directions

Three fitted candidates were judged against the bare parent on executable contracts and none raised the solved share. A
late attention fit repaired one compact puzzle and broke another through presentation. A recurrent fit regressed a passing
leg while spending more tokens. An attention fit at the serving layer tied twice with token savings that a repeat withdrew
as noise. Both matched contrasts used for fitting came from repeated runs of one compact example, because protected
controls flip about half the time and stall fitting readiness more often than missing pairs do. Untouched examples now
measure three in fourteen solved, dominated by ceiling exhaustion plus one wrong rule. No binding, no promotion, criteria
untouched.
"""


def main() -> int:
    text = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
    if SECTION.strip() in text:
        print("section already present")
        return 0
    TARGET.write_text(text.rstrip() + "\n" + SECTION, encoding="utf-8")
    print(f"appended {len(SECTION.splitlines())} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
