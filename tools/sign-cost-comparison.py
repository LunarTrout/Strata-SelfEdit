"""UNRELIABLE: compares token savings across signs but disagrees with summarise-tagged-runs.py.

Why kept. It reproduced batch means with the opposite sign and a different pair count than the accepted tool, so its
numbers must not be quoted; the accepted path remains summarise-tagged-runs.py and per-dose-savings.py.

Usage:  python tools/sign-cost-comparison.py TRIAL...
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent.parent


def savings(trial: str) -> list[int]:
    data = json.loads((ROOT / "trials" / trial / "result.json").read_text(encoding="utf-8"))
    values: list[int] = []
    for pair in (data.get("pairs") or []):
        base = ((pair.get("base") or {}).get("usage") or {}).get("completion_tokens")
        cand = ((pair.get("candidate") or {}).get("usage") or {}).get("completion_tokens")
        if base and cand and pair.get("verdict") != "both_failed":
            values.append(cand - base)
    return values


def describe(label: str, values: list[int]) -> None:
    if not values:
        print(f"{label:<18} n  0 (no comparable pairs)")
        return
    spread = stdev(values) if len(values) > 1 else 0.0
    print(f"{label:<18} n {len(values):>2} mean {mean(values):>7.0f} sd {spread:>6.0f}")


def main() -> int:
    """Report per-trial differences and cross-sign comparison; signs match summarise-tagged-runs (candidate minus base)."""
    trials = sys.argv[1:]
    for trial in trials:
        describe(trial[:8], savings(trial))
    if len(trials) > 1:
        pooled = [v for trial in trials for v in savings(trial)]
        describe("pooled", pooled)
    return 0


if __name__ == "__main__":
    sys.exit(main())
