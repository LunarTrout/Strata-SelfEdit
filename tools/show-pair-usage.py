"""Print per-case base/candidate usage and verdicts from a trial's result.json.

Why this exists. Inline python -c with f-string braces broke under PowerShell 5.1 quoting, twice in this
session's spirit: the fix is a file, not a cleverer escape. This prints completion and reasoning tokens for
both legs of every pair plus whether the base leg was cached, which is what decides whether a win or loss
cost anything real.

Usage:  python tools/show-pair-usage.py TRIAL_ID
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def tokens(leg):
    usage = (leg or {}).get("usage") or {}
    details = usage.get("completion_tokens_details") or {}
    return int(usage.get("completion_tokens") or 0), int(details.get("reasoning_tokens") or 0)


def main() -> int:
    trial_id = sys.argv[1]
    result = json.loads((ROOT / "trials" / trial_id / "result.json").read_text(encoding="utf-8"))
    pairs = list(result.get("pairs") or []) or list(result.get("baseline") or [])
    print(f"{'case':<24} {'verdict':<13} {'base c/r':>14} {'cand c/r':>14} {'cached':>7}")
    print("-" * 76)
    for pair in pairs:
        base_c, base_r = tokens(pair.get("base"))
        cand_c, cand_r = tokens(pair.get("candidate"))
        cached = str((pair.get("base") or {}).get("cached"))
        candidate = f"{cand_c}/{cand_r}" if pair.get("candidate") else "-"
        print(f"{str(pair.get('case')):<24} {str(pair.get('verdict')):<13} "
              f"{f'{base_c}/{base_r}':>14} {candidate:>14} {cached:>7}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
