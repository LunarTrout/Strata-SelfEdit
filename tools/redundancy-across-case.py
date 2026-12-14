"""Correlate redundant identical writes with completion across every non-cached leg of one case.

Why this exists. Six readings gave r near one; a larger sample says whether that holds or was small-n luck.

Usage:  python tools/redundancy-across-case.py CASE [--exclude cached]
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WRITE_RE = re.compile(r"write_file -> wrote (\d+) chars to (\S+)")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    case_id = args[0] if args else "regression-2048-move-ws"
    rows = []
    for leg_path in sorted((ROOT / "trials").glob(f"*/{case_id}.base.json")):
        try:
            leg = json.loads(leg_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        usage = leg.get("usage") or {}
        completion = int(usage.get("completion_tokens") or 0)
        if not completion:
            continue
        lines = [str(line) for line in str(leg.get("content") or "").strip().splitlines()]
        sizes: dict[str, Counter] = {}
        for size, name in WRITE_RE.findall("\n".join(lines)):
            sizes.setdefault(name, Counter())[int(size)] += 1
        redundant = sum(sum(counter.values()) - len(counter) for counter in sizes.values())
        rows.append((redundant, completion))

    print(f"case {case_id}: legs with transcripts and usage: {len(rows)}")
    zero = [c for r, c in rows if r == 0]
    looped = [c for r, c in rows if r >= 1]
    for label, group in (("no redundant", zero), ("one or more", looped)):
        if group:
            print(f"  {label:<14} n={len(group):<3} min={min(group)} median={sorted(group)[len(group)//2]} max={max(group)}")
    if len(rows) > 2:
        xs = [r for r, _ in rows]
        ys = [c for _, c in rows]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
        print(f"  Pearson r = {round(num / den, 3) if den else 'undefined'} (n={len(rows)})")
        # A marker claim needs a test, not just medians: Welch's t compares cost between the two groups.
        from scipy import stats
        result = stats.ttest_ind(looped, zero, equal_var=False)
        print(f"  Welch t: t={round(float(result.statistic), 3)} p={float(result.pvalue):.4g} "
              f"(median {sorted(looped)[len(looped)//2]} vs {sorted(zero)[len(zero)//2]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
