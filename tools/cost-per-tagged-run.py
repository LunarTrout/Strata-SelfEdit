"""Report wall-clock and token cost of today's tagged runs so future measurement budgets can be planned.

Usage:  python tools/cost-per-tagged-run.py TRIAL_ID [TRIAL_ID ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ids = sys.argv[1:] or ["d11cede41653ebd87f3a4ccc", "f515da641c69c6f7c911d642", "0df301912ee2d0bb6a88172c"]
    for trial_id in ids:
        result_path = ROOT / "trials" / trial_id / "result.json"
        if not result_path.is_file():
            print(f"{trial_id[:8]}: missing result")
            continue
        result = json.loads(result_path.read_text(encoding="utf-8"))
        summary = result.get("summary") or {}
        elapsed = float(summary.get("elapsed_s") or 0.0)
        spent = int(summary.get("tokens_spent") or 0)
        legs = len(result.get("baseline") or []) + sum(2 for _ in result.get("pairs") or [])
        rate = spent / elapsed if elapsed else 0.0
        print(f"{trial_id[:8]}: {legs:>3} legs, {elapsed:>7.1f} s, {spent:>7} tokens -> {rate:>6.0f} tok/s, "
              f"{elapsed / max(legs, 1):>5.1f} s per leg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
