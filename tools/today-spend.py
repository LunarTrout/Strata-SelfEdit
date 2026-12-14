"""Summarise today's trial spend: how many runs, tokens and wall time the session consumed.

Usage:  python tools/today-spend.py
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    cutoff = time.time() - 6 * 3600
    count = tokens = 0
    elapsed = 0.0
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        if result_path.stat().st_mtime < cutoff:
            continue
        try:
            summary = json.loads(result_path.read_text(encoding="utf-8")).get("summary") or {}
        except (OSError, ValueError):
            continue
        count += 1
        tokens += int(summary.get("tokens_spent") or 0)
        elapsed += float(summary.get("elapsed_s") or 0.0)
    print(f"recent trials: {count} | tokens {tokens} | wall {elapsed / 60:.1f} min")
    return 0


if __name__ == "__main__":
    sys.exit(main())
