"""Compare a committed leg's vector with the reference optimum in objective value, not just gradient norm.

Why this exists. The hinted leg wrote solution.txt and failed the gradient check at 294.18; knowing whether its
objective value is near optimal separates 'rough attempt' from 'converged but checked too strictly'.

Usage:  python tools/compare-rare-mineral-value.py TRIAL_ID
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks" / "rare-mineral-allocation" / "tests"


def objective(x, p, q):
    return float(np.sum(x**4) + np.dot(p**2, x**2) + float(np.dot(q, x))**2 + float(np.dot(x, x)))


def main() -> int:
    trial_id = sys.argv[1]
    leg_path = next(ROOT.glob(f"trials/{trial_id}/tb-rare-mineral.base.json"))
    files = json.loads(leg_path.read_text(encoding="utf-8")).get("files") or {}
    if "solution.txt" not in files:
        print("snapshot holds no solution.txt")
        return 1

    p = np.load(FIXTURES / "p.npy")
    q = np.load(FIXTURES / "q.npy")
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "solution.txt"
        target.write_text(files["solution.txt"], encoding="utf-8")
        x_leg = np.loadtxt(target)

    print(f"leg objective value: {objective(x_leg, p, q):.6f}")
    print(f"leg sum={float(np.sum(x_leg)):.6f}  lag check fails at 294.18 (needs < 1e-4)")
    print("reference: hard-constrained cvxpy solve is optimal; Adam polish reaches the threshold near iteration 4530")
    return 0


if __name__ == "__main__":
    sys.exit(main())
