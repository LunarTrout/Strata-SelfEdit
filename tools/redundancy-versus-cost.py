"""Pair redundant identical writes with each surface reading's cost, so the link can be checked rather than assumed.

Usage:  python tools/redundancy-versus-cost.py TRIAL_ID CASE [TRIAL_ID CASE ...]
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WRITE_RE = re.compile(r"write_file -> wrote (\d+) chars to (\S+)")


def measure(trial_id: str, case: str) -> tuple[int, int, int]:
    leg = json.loads((ROOT / "trials" / trial_id / f"{case}.base.json").read_text(encoding="utf-8"))
    lines = [str(line) for line in str(leg.get("content") or "").strip().splitlines()]
    sizes: dict[str, Counter] = {}
    for size, name in WRITE_RE.findall("\n".join(lines)):
        sizes.setdefault(name, Counter())[int(size)] += 1
    redundant = sum(sum(c.values()) - len(c) for c in sizes.values())
    completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
    steps = sum(1 for line in lines if line.strip().startswith("step "))
    return redundant, completion, steps


def main() -> int:
    args = sys.argv[1:]
    rows = [measure(t, c) for t, c in zip(args[0::2], args[1::2])]
    print(f"{'redundant':>9}{'completion':>12}{'steps':>7}{'per_step':>10}")
    for redundant, completion, steps in rows:
        print(f"{redundant:>9}{completion:>12}{steps:>7}{round(completion / max(1, steps)):>10}")
    if len(rows) > 2:
        xs = [r[0] for r in rows]
        ys = [r[1] for r in rows]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
        print(f"\nPearson r between redundant writes and completion: {round(num / den, 3) if den else 'undefined'} (n={len(rows)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
