"""Append the new fork capture record to the experience log.

Why this exists. The first short fork with slack has now been captured on both legs.

Usage:  python tools/append-new-fork-scan.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"

SECTION = """
## New short fork captured

Both repetitions of a compact attention puzzle failed against executable comparisons with about two thousand tokens each,
while an unrelated task passed in the same run, giving a failing episode whose prefix fits inside capture limits. Scans
of the two branches completed after one silent loss was retried with a non factored setup identifier when the engine
rejected cached factored requests without a bound adapter identity. Comparing branch states directly gives relative
differences around one point three with weak alignment because the branches diverge early, so directions must come from
least squares fitting rather than hand differences. This is the usable material for a mechanism that has not been tried
before, and it replaces reuse of magnitudes already closed by recorded harm.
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
