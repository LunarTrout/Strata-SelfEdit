"""Tally leg finish reasons against budget flags across recorded runs.

Prediction: failures without a shape mismatch should mostly end by exhaustion.

Usage:  python tools/finish-versus-budget.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    counts: Counter[tuple] = Counter()
    for leg in sorted(ROOT.glob("trials/*/*.base.json")):
        body = json.loads(leg.read_text(encoding="utf-8"))
        counts[(str(body.get("finish")), bool(body.get("budget_wall")), bool(body.get("contract_budget_exhausted")))] += 1
    ordered = sorted(counts.items(), key=lambda item: -item[1])
    print(json.dumps({f"finish={f}|wall={w}|contract={c}": n for (f, w, c), n in ordered}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
