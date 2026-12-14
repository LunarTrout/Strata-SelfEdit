"""Report completion-per-step cost and headroom under the ceiling for passing frontier legs.

Why this exists. The confirmed surface (regression-2048-move-ws) passed three times at 9 469, 24 618 and 37 915
completion under a 40 000 ceiling; the third reading left only 2 085 tokens of slack. Huarong's invalid verdict
came from being cut eleven tokens short of its ceiling, so thin headroom is a known failure mode, not a risk.

Usage:  python tools/per-step-cost.py TRIAL_ID CASE [TRIAL_ID CASE ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def leg(trial_id: str, case: str) -> dict:
    path = ROOT / "trials" / trial_id / f"{case}.base.json"
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    args = sys.argv[1:]
    if len(args) % 2:
        raise SystemExit("pass TRIAL_ID CASE pairs")
    rows = []
    for trial_id, case in zip(args[0::2], args[1::2]):
        data = leg(trial_id, case)
        usage = data.get("usage") or {}
        completion = int(usage.get("completion_tokens") or 0)
        lines = [str(line) for line in str(data.get("content") or "").strip().splitlines()]
        steps = sum(1 for line in lines if line.strip().startswith("step "))
        ceiling = int(data.get("max_tokens") or 0) or None
        rows.append((case, trial_id[:8], steps, completion, ceiling))

    print(f"{'case':<24}{'trial':<10}{'steps':>6}{'completion':>12}{'per_step':>10}{'ceiling':>9}{'slack':>8}")
    for case, trial, steps, completion, ceiling in rows:
        per_step = round(completion / steps) if steps else 0
        slack = (ceiling - completion) if ceiling else 0
        print(f"{case:<24}{trial:<10}{steps:>6}{completion:>12}{per_step:>10}{str(ceiling):>9}{slack:>8}")
    completions = [r[3] for r in rows]
    if len(completions) > 1:
        print(f"\nspread across readings: {max(completions) - min(completions)} tokens "
              f"({round(max(completions) / max(1, min(completions)), 2)}x)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
