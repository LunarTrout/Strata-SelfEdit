"""Report prompt-token growth per step across a case's legs, since accumulated context sizes budgets.

Why this exists. Workspace episodes carry their transcript forward, so prompt tokens rise with steps; knowing the
slope says how much budget a longer allowance actually needs.

Usage:  python tools/prompt-growth-per-case.py CASE [CASE ...]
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
            usage = leg.get("usage") or {}
            prompt = int(usage.get("prompt_tokens") or 0)
            lines = [str(line) for line in str(leg.get("content") or "").strip().splitlines()]
            steps = sum(1 for line in lines if line.strip().startswith("step "))
            if prompt and steps:
                rows.append((steps, prompt, prompt // steps))
        if not rows:
            print(f"{case_id}: no usable legs")
            continue
        rows.sort()
        print(f"{case_id}: legs={len(rows)} steps {rows[0][0]}-{rows[-1][0]}, "
              f"prompt/step min={min(r[2] for r in rows)} median={sorted(r[2] for r in rows)[len(rows)//2]} "
              f"max={max(r[2] for r in rows)}")
        for steps, prompt, per in rows[:3]:
            print(f"   steps={steps:<3} prompt={prompt:<7} per_step={per}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
