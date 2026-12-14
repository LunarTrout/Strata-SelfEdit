"""List legs whose recorded conversation is short enough for a layer scan, with their task names.

Why this exists. Scans accept prefixes up to eight thousand tokens, so the next contrast pair must come from a leg
that fits without truncation.

Usage:  python tools/rank-short-trajectory-legs.py [--limit 6]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=6)
    options = parser.parse_args()

    rows = []
    for path in (ROOT / "trials").glob("*/*.base.json"):
        leg = json.loads(path.read_text(encoding="utf-8"))
        if not leg.get("pi_events"):
            continue
        text = str(leg.get("content") or "")
        rows.append((len(text), path))
    rows.sort()
    for length, path in rows[: options.limit]:
        print(f"{path.parent.name[:12]} {path.stem:<24} chars {length}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
