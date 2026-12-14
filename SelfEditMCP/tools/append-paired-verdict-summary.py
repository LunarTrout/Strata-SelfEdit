"""Append the paired verdict record for tonight's candidates to the experience log.

Why this exists. Both a positive looking run and its repeat matter, so neither may be quoted alone.

Usage:  python tools/append-paired-verdict-summary.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "docs" / "SELFEDIT-EXPERIENCE.md"

SECTION = """
## Paired verdicts on fitted contrast factors

Attention output factors regressed passing references at full magnitude and at quarter and tenth magnitude alike, with
identity proofs on both legs. A recurrent output factor initially produced three wins, but repeating the package turned
those into ties plus one regression while its fork had already disagreed at baseline. Verdicts on this family are
dominated by baseline instability, so no candidate is promoted and future work needs a deterministic target first.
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
