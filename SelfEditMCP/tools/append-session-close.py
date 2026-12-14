"""Append tonight's closing record to the experience log without rewriting earlier findings.

Why this exists. Both negative paired results and unrepeated wins must survive for later sessions.

Usage:  python tools/append-session-close.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"

SECTION = """
## Closing record

Paired judging resumed after the leadership record was aligned with the served runtime, keeping parent empty and the
original file backed up. Attention output factors regressed passing references at full, quarter and tenth magnitude with
identity proofs on both legs, and the harness closed one adapter automatically after recording harm. A recurrent factor
won three comparisons once, then tied twice and lost once when repeated, so that signal is not credited. Measured
context: benchmark legs pass about half of development cases but only two in ten untouched examples, losses split
between wrong grids, presentation and exhaustion, and short reference questions fail whenever answers omit canonical
tokens. Workspace tasks polarise by budget instead of showing stable mistakes, which blocks fork based fitting until a
case fails with slack.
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
