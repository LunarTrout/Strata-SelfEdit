"""Compare thinking length between base and candidate legs within paired runs.

Usage:  python tools/compare-think-tokens-per-side.py TRIAL_ID=LABEL [TRIAL_ID=LABEL ...]
"""

from __future__ import annotations

import json
import sys
from statistics import mean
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
        base_think, cand_think = [], []
        def think_of(leg: dict) -> int:
            usage = leg.get("usage") or {}
            details = usage.get("completion_tokens_details") or {}
            return int(details.get("reasoning_tokens") or 0)

        for pair in data.get("pairs") or []:
            base_think.append(think_of(pair.get("base") or {}))
            cand_think.append(think_of(pair.get("candidate") or {}))
        nz_b = [t for t in base_think if t]
        nz_c = [t for t in cand_think if t]
        print(f"{label}: base think mean {mean(nz_b) if nz_b else 0:.0f} (n={len(nz_b)}) | "
              f"candidate {mean(nz_c) if nz_c else 0:.0f} (n={len(nz_c)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
