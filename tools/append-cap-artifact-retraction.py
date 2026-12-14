"""Append the retraction that screening wins came from reduced budgets to the experience log.

Why this exists. Future sessions must not read those wins as capability growth.

Usage:  python tools/append-cap-artifact-retraction.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"

SECTION = """
## Screening wins were budget artifacts

Two rank one factors fitted from real branch states were screened on the benchmark subset. Under reduced token caps they turned several cases from failure to success, but under full reasoning both produced ties only, with no losses and no wins. The difference therefore belongs to behaviour when the budget binds, not to ability at frontier settings, and promotion would still require executable paired packages.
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
