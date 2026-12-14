"""Show where a failing branch and a passing branch of the same task first diverge.

Why this exists. The contract asks for the first violated checkable operation before an answer is written, so events
are compared step by step rather than judged from final text alone.

Usage:  python tools/diff-branch-trajectories.py TRIAL_ID CASE_A CASE_B [--chars 300]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(trial: str, case: str) -> dict:
    path = ROOT / "trials" / trial / f"{case}.base.json"
    return json.loads(path.read_text(encoding="utf-8"))


def describe(event: dict, chars: int) -> str:
    action = event.get("action") or {}
    tool = action.get("tool", "?")
    args = action.get("args") or {}
    detail = args.get("path") or args.get("command") or str(args.get("content", ""))[:chars]
    return f"{tool}({str(detail)[:chars]})"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial")
    parser.add_argument("case_a")
    parser.add_argument("case_b")
    parser.add_argument("--chars", type=int, default=240)
    options = parser.parse_args()

    first = load(options.trial, options.case_a)
    second = load(options.trial, options.case_b)
    steps = max(len(first.get("events") or []), len(second.get("events") or []))
    for index in range(steps):
        left = (first.get("events") or [None] * steps)[index] if index < len(first.get("events") or []) else None
        right = (second.get("events") or [None] * steps)[index] if index < len(second.get("events") or []) else None
        print(f"step {index + 1}: A {describe(left, options.chars) if left else '-'}")
        print(f"         B {describe(right, options.chars) if right else '-'}")
    print(f"A verdict text tail: {(first.get('content') or '')[-options.chars:].encode('ascii', 'replace').decode()}")
    print(f"B verdict text tail: {(second.get('content') or '')[-options.chars:].encode('ascii', 'replace').decode()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
