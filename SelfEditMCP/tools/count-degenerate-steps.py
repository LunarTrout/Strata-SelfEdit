"""Count how many steps of past workspace episodes were wasted rather than spent on work.

Why this exists. Two defects surfaced recently: a reply declaring 'final' before its tool call ended an episode
at step one (trial 99fed2cd), and dna-assembly burned five of twenty-four steps on 'unknown tool None'. Both are
measurement losses, not behaviour, so their rate across existing legs tells how far frontier verdicts can be trusted.

Scans trials/*/CASE.base.json transcripts for three patterns:
  * terminated at a final declaration in the first few steps
  * steps returning 'unknown tool None'
  * repeated writes of identical size to the same file

Usage:  python tools/count-degenerate-steps.py [--limit FILES]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WRITE_RE = re.compile(r"write_file -> wrote (\d+) chars to (\S+)")
UNKNOWN_RE = re.compile(r"unknown tool None")


def scan(path: Path) -> dict | None:
    try:
        leg = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    lines = [str(line) for line in str(leg.get("content") or "").strip().splitlines()]
    if not lines:
        return None
    writes = WRITE_RE.findall("\n".join(lines))
    sizes: dict[str, list[int]] = {}
    for size, name in writes:
        sizes.setdefault(name, []).append(int(size))
    repeated = sorted(n for n, s in sizes.items() if len(s) > 1 and len(set(s)) == 1)
    early_final = any(l.strip().startswith(("step 1:", "step 2:", "step 3:")) and ": final" in l for l in lines)
    return {
        "case": path.stem.split(".")[0],
        "steps": len(lines),
        "wasted_tools": sum(1 for line in lines if UNKNOWN_RE.search(line)),
        "early_final": early_final,
        "identical_rewrites": repeated,
        "verdict": leg.get("verdict") or (leg.get("usage") is not None and "?"),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    paths = sorted((ROOT / "trials").glob("*/*.base.json"))
    if args.limit:
        paths = paths[-args.limit:]
    rows = [row for row in (scan(path) for path in paths) if row]
    print(f"legs scanned: {len(rows)}")
    if not rows:
        return 0
    wasted = [r for r in rows if r["wasted_tools"]]
    early = [r for r in rows if r["early_final"]]
    repeat = [r for r in rows if r["identical_rewrites"]]
    short = [r for r in rows if r["steps"] <= 3]
    print(f"  legs with 'unknown tool None' steps: {len(wasted)}")
    print(f"  legs terminating on a final within 3 steps: {len(early)}")
    print(f"  legs rewriting one file at identical size: {len(repeat)}")
    print(f"  legs that used 3 or fewer steps: {len(short)}")
    for row in sorted(rows, key=lambda r: -r["wasted_tools"])[:8]:
        print(f"    {row['case']:<24} steps={row['steps']:<3} wasted={row['wasted_tools']:<2} "
              f"early_final={row['early_final']} repeats={row['identical_rewrites']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
