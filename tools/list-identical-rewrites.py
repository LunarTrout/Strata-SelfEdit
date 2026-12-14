"""List legs containing byte-identical rewrites and how many times each repeated.

Why this exists. The no-op hint fires only when a write repeats what the file already holds; before measuring it,
worth knowing which stored legs contain that pattern at all, and how heavily.

Usage:  python tools/list-identical-rewrites.py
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
    paths = sorted((ROOT / "trials").glob("*/*.base.json"))
    hits: list[tuple[str, str, int, Counter]] = []
    case_totals: Counter = Counter()
    for path in paths:
        try:
            leg = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        lines = [str(line) for line in str(leg.get("content") or "").strip().splitlines()]
        sizes: dict[str, Counter] = {}
        for size, name in WRITE_RE.findall("\n".join(lines)):
            sizes.setdefault(name, Counter())[int(size)] += 1
        repeated = {name: counter for name, counter in sizes.items() if any(n > 1 for n in counter.values())}
        if repeated:
            case = path.stem.split(".")[0]
            case_totals[case] += 1
            redundant = sum(sum(counter.values()) - len(counter) for counter in repeated.values())
            hits.append((path.parent.name[:8], case, redundant, repeated))
    print(f"legs scanned: {len(paths)}; legs with identical rewrites: {len(hits)}")
    for trial, case, extra, repeated in sorted(hits, key=lambda item: -item[2])[:10]:
        detail = ", ".join(f"{name}: {dict(counter)}" for name, counter in repeated.items())
        print(f"  {trial}  {case:<22} redundant_writes={extra:<3} {detail}")
    if case_totals:
        print("\nby case:", dict(case_totals.most_common()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
