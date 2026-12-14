"""Report redundancy and cost for the legs where self-checks disagreed with grading.

Why this exists. Four such legs were found; if they cluster in the expensive band, the disagreement is a symptom of
thrashing rather than of careless verification.

Usage:  python tools/band-of-disagreeing-legs.py PREFIX [PREFIX ...]
"""

from __future__ import annotations

import glob
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WRITE_RE = re.compile(r"write_file -> wrote (\d+) chars to (\S+)")


def main() -> int:
    for prefix in sys.argv[1:]:
        paths = glob.glob(str(ROOT / "trials" / (prefix + "*") / "*.base.json"))
        if not paths:
            print(f"{prefix}: no base artifact")
            continue
        leg = json.loads(Path(paths[0]).read_text(encoding="utf-8"))
        lines = [str(line) for line in str(leg.get("content") or "").strip().splitlines()]
        sizes: dict[str, Counter] = {}
        for size, name in WRITE_RE.findall("\n".join(lines)):
            sizes.setdefault(name, Counter())[int(size)] += 1
        redundant = sum(sum(counter.values()) - len(counter) for counter in sizes.values())
        usage = leg.get("usage") or {}
        print(f"{prefix} redundant={redundant:<3} completion={usage.get('completion_tokens')} "
              f"reasoning={(usage.get('completion_tokens_details') or {}).get('reasoning_tokens')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
