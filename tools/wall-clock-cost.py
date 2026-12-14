"""Report seconds per thousand completion tokens across a case's legs, for planning trial budgets.

Why this exists. The lease is exclusive, so knowing wall-clock cost per unit of work says how many readings fit in a
window; token counts alone understate long-running episodes.

Usage:  python tools/wall-clock-cost.py CASE [CASE ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    cases = sys.argv[1:] or ["regression-2048-move-ws"]
    for case_id in cases:
        rows = []
        for leg_path in sorted((ROOT / "trials").glob(f"*/{case_id}.base.json")):
            try:
                leg = json.loads(leg_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            elapsed = float(leg.get("elapsed_s") or 0)
            completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
            if elapsed > 1 and completion:
                rows.append((elapsed, completion, 1000 * elapsed / completion))
        if not rows:
            print(f"{case_id}: no timed legs")
            continue
        rates = sorted(r[2] for r in rows)
        print(f"{case_id}: legs={len(rows)} median={rates[len(rates)//2]:.1f} s/1k min={rates[0]:.1f} max={rates[-1]:.1f}")
        slowest = max(rows, key=lambda item: item[2])
        print(f"   slowest: {slowest[2]:.1f} s/1k for {slowest[1]} tokens in {slowest[0]:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
