"""Compare base-leg token distributions between the old and new checkpoints on chosen cases.

Why this exists. Every number in this session now describes one of two different model files, and the useful
comparison is not a single pair but the distribution each serve produces on the same case. This reads the
tables produced by tools/compare-across-swap.py (one per case) and reports n, mean, sd and range for base legs
under runtime prefix a3026f1d (Q4_K trunk) versus 382dc046 (IQ3_XXS trunk).

Encoding note: PowerShell redirection writes UTF-16 with BOM, so the reader sniffs bytes rather than assuming.

Usage:  python tools/compare-checkpoints.py CASE_NAME [CASE_NAME ...]
"""

from __future__ import annotations

import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD, NEW = "a3026f1d", "382dc046"


def read_rows(path: Path):
    raw = path.read_bytes()
    text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8")
    rows = []
    for line in text.splitlines():
        parts = line.split()
        # Column layout of compare-across-swap: runtime, trial, case, verdict, completion, reasoning, hedges.
        # The first draft read the verdict from index 4 and completions from 5, which yielded "no readings"
        # for tables that plainly contained them.
        if len(parts) >= 5 and parts[0] in (OLD, NEW) and parts[4].isdigit():
            rows.append((parts[0], parts[3], int(parts[4]), int(parts[5]) if parts[5].isdigit() else 0))
    return rows


def describe(values):
    if not values:
        return "no readings"
    sd = round(statistics.stdev(values)) if len(values) > 1 else "-"
    return f"n={len(values):<3} mean={statistics.mean(values):>7.0f} sd={str(sd):>5} range={max(values)-min(values)}"


def main() -> int:
    names = sys.argv[1:] or ["boolean_expressions-0", "word_sorting-0"]
    for name in names:
        path = ROOT / "tools" / f"_swap-{name.replace('_', '-')}.txt"
        alt = ROOT / "tools" / "_swap.txt" if name == "tb-dna-assembly" else None
        target = path if path.is_file() else (alt if alt and alt.is_file() else None)
        if target is None:
            print(f"{name:<24} no table found")
            continue
        rows = read_rows(target)
        old = [r[2] for r in rows if r[0] == OLD and r[1].startswith("base:")]
        new = [r[2] for r in rows if r[0] == NEW and r[1].startswith("base:")]
        print(f"{name:<24} old(Q4_K): {describe(old)}")
        print(f"{'':<24} new(IQ3):  {describe(new)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
