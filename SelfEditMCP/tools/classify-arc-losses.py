"""Split recorded attention benchmark losses into formatting, rule and truncation causes.

Why this exists. Only rule errors describe ability, so the share of each cause is counted before any claim about the model.

Usage:  python tools/classify-arc-losses.py [--limit 40]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=40)
    options = parser.parse_args()

    counts = {"format": 0, "rule": 0, "truncated": 0, "pass": 0}
    for path in sorted((ROOT / "trials").glob("*/result.json"), key=lambda item: item.stat().st_mtime)[-options.limit:]:
        report = json.loads(path.read_text(encoding="utf-8"))
        for row in (report.get("baseline") or []) + (report.get("pairs") or []):
            if not str(row.get("case", "")).startswith("arc"):
                continue
            verdict = row.get("verdict")
            if verdict == "pass":
                counts["pass"] += 1
                continue
            detail = json.dumps(row.get("graders") or {}) + str(row.get("reason") or "")
            usage = (row.get("base") or {}).get("usage") or {}
            if usage.get("completion_tokens", 0) >= 29000:
                counts["truncated"] += 1
            elif "TypeError" in detail or "not iterable" in detail:
                counts["format"] += 1
            else:
                counts["rule"] += 1
    print(json.dumps(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
