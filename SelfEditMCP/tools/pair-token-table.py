"""Print per-pair completion tokens for both legs of a trial so effect size can be judged in context.

Usage:  python tools/pair-token-table.py TRIAL_ID
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    trial = sys.argv[1] if len(sys.argv) > 1 else "55378e3c4fecae204e7604d2"
    data = json.loads((ROOT / "trials" / trial / "result.json").read_text(encoding="utf-8"))
    base_total: list[int] = []
    cand_total: list[int] = []
    for pair in data.get("pairs") or []:
        base_usage = (pair.get("base") or {}).get("usage") or {}
        cand_usage = (pair.get("candidate") or {}).get("usage") or {}
        base_tokens = base_usage.get("completion_tokens") or 0
        cand_tokens = cand_usage.get("completion_tokens") or 0
        base_total.append(base_tokens)
        cand_total.append(cand_tokens)
        print(f"{pair.get('case', '?')[-24:]:<26} base {base_tokens:>5} candidate {cand_tokens:>5} diff {cand_tokens - base_tokens:>5}")
    if base_total:
        print(f"means base {mean(base_total):.0f} candidate {mean(cand_total):.0f} saving {mean(base_total) - mean(cand_total):.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
