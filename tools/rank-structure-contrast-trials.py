"""Rank recorded runs that contain both a passing leg and a presentation shaped failure.

Why this exists. A direction fitted from those two legs would target output structure explicitly.

Usage:  python tools/rank-structure-contrast-trials.py [limit]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def grid_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip().startswith("[")]


def classify(answer: str) -> str:
    lines = grid_lines(answer)
    if not lines:
        return "rule"
    if len(lines) > 1 and lines[0].count("[") == 1:
        return "format"
    return "pass_like"


def main() -> int:
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    rows = []
    for path in sorted((ROOT / "trials").glob("*/result.json")):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        passes = formats = 0
        for entry in (document.get("cases") or []):
            verdict = entry.get("verdict")
            text = str(entry.get("answer") or entry.get("tail") or "")
            if verdict == "pass":
                passes += 1
            elif verdict == "fail" and classify(text) == "format":
                formats += 1
        if passes and formats:
            rows.append((path.parent.name[:12], passes, formats))
    rows.sort(key=lambda row: -(row[1] + row[2]))
    print(json.dumps({"runs_with_structure_contrast": rows[:limit]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
