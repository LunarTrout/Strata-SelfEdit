"""Append the candidate state to the experience document, keeping it append-only.

Why this exists. Findings belong in a growing log so later sessions can trust them without re-running anything.

Usage:  python tools/append-candidate-state.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"

SECTION = """
## Candidates from real branch states (night session)

Fitting used pre-edit snapshots captured along both branches at position 3000, with a protected row from another site;
every candidate is rank one at scale one and passed the contract audit with zero problems. Directions across layers are
essentially unrelated, so each site encodes its own contrast and none replaces another. Divergence alone does not
predict fit quality: layer twenty one differs strongly yet fits loosely. Measured magnitudes put layer twenty three
first, with its predicted shift exceeding the spread between the two states by a factor of about 1.28.

Screening is blocked only by identity mismatch between the served engine and the published leader; candidate order,
package and ceiling slice are recorded in the handoff for the next session.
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
