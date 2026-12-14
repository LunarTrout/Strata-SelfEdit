"""List bench cases sorted by prompt length so short verbatim prompts can be chosen for captures.

Usage:  python tools/rank-bench-by-length.py [--limit 8]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=8)
    options = parser.parse_args()

    rows: list[tuple[int, str, str]] = []
    for path in sorted(ROOT.glob("bench/*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        cases = data.get("cases", []) if isinstance(data, dict) else data
        for case in cases:
            prompt = case.get("input")
            if isinstance(prompt, dict):
                prompt = prompt.get("prompt", "")
            rows.append((len(prompt or ""), case.get("id", "?"), path.name))
    rows.sort()
    for length, case_id, name in rows[: options.limit]:
        print(f"{length:>6} {case_id:<28} {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
