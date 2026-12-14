"""Split recent trial spend into cheap paired runs and expensive frontier runs by tokens per leg.

Usage:  python tools/split-spend-by-leg-cost.py [--threshold 3000]
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    threshold = 3000
    if "--threshold" in sys.argv:
        threshold = int(sys.argv[sys.argv.index("--threshold") + 1])
    cutoff = time.time() - 6 * 3600
    cheap = expensive = 0
    cheap_tokens = expensive_tokens = 0
    cheap_time = expensive_time = 0.0
    for result_path in sorted(ROOT.glob("trials/*/result.json")):
        if result_path.stat().st_mtime < cutoff:
            continue
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        summary = result.get("summary") or {}
        spent = int(summary.get("tokens_spent") or 0)
        elapsed = float(summary.get("elapsed_s") or 0.0)
        legs = len(result.get("baseline") or []) + sum(2 for _ in result.get("pairs") or [])
        per_leg = spent / legs if legs else 0
        if per_leg >= threshold:
            expensive += 1
            expensive_tokens += spent
            expensive_time += elapsed
        else:
            cheap += 1
            cheap_tokens += spent
            cheap_time += elapsed

    print(f"cheap (<{threshold} tok/leg): {cheap} trials, {cheap_tokens} tokens, {cheap_time / 60:.1f} min")
    print(f"expensive: {expensive} trials, {expensive_tokens} tokens, {expensive_time / 60:.1f} min")
    return 0


if __name__ == "__main__":
    sys.exit(main())
