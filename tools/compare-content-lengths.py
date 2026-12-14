"""Compare answer content length between base and candidate legs of paired runs.

Usage:  python tools/compare-content-lengths.py TRIAL_ID=LABEL [TRIAL_ID=LABEL ...]
"""

from __future__ import annotations

import json
import sys
from statistics import mean, median
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    specs = sys.argv[1:] or ["09debfb5a12ce7979344badd=plus20", "7f306a73b823b6c69852fbf1=m20wide"]
    for spec in specs:
        trial_id, _, label = spec.partition("=")
        path = ROOT / "trials" / trial_id / "pairs.partial.json"
        if not path.is_file():
            print(f"{label}: no pairs file")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        base_len = [len(str((p.get("base") or {}).get("content") or "")) for p in data.get("pairs") or []]
        cand_len = [len(str((p.get("candidate") or {}).get("content") or "")) for p in data.get("pairs") or []]
        print(f"{label}: base mean {mean(base_len):.0f} median {median(base_len):.0f} | "
              f"candidate mean {mean(cand_len):.0f} median {median(cand_len):.0f} (n={len(base_len)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
