"""Re-run the rare-mineral oracle against a stored leg's snapshot to see which assertion failed.

Why this exists. Trial 04baae2e wrote solution.txt after the deliverable hint fired, yet was graded fail; the three
checks are cheap to evaluate locally with the repository fixtures, so the failure can be named instead of guessed.

Usage:  python tools/check-rare-mineral-snapshot.py TRIAL_ID
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks" / "rare-mineral-allocation" / "tests"


def main() -> int:
    trial_id = sys.argv[1]
    leg_path = next(ROOT.glob(f"trials/{trial_id}/tb-rare-mineral.base.json"))
    files = json.loads(leg_path.read_text(encoding="utf-8")).get("files") or {}
    solution = files.get("solution.txt")
    if not solution:
        print("snapshot holds no solution.txt")
        return 1

    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "solution.txt"
        target.write_text(solution, encoding="utf-8")
        x = np.loadtxt(target)
        p = np.load(FIXTURES / "p.npy")
        q = np.load(FIXTURES / "q.npy")

        def relu(v):
            return np.maximum(0, v)

        orig_grad = 4 * x**3 + 2 * (p**2) * x + 2 * np.dot(q, x) * q + 2 * 1 * x
        lag_grad = orig_grad + 2 * 500 * (np.sum(x) - 500) * np.ones_like(x)
        lag_grad += 2 * 500 * relu(x - 10)
        lag_grad -= 2 * 500 * relu(-x)
        lag_norm = float(np.linalg.norm(lag_grad, ord=2))
        orig_norm = float(np.linalg.norm(orig_grad, ord=2))

        print(f"shape={x.shape} sum={float(np.sum(x)):.6f} min={float(x.min()):.4f} max={float(x.max()):.4f}")
        print(f"lag_norm={lag_norm:.6g}  orig_norm={orig_norm:.6g}  (need any < 1e-4)")
        print(f"gradient check passes: {any(n < 1e-4 for n in (lag_norm, orig_norm))}")
        print(f"sum check passes: {bool(np.isclose(float(np.sum(x)), 500, atol=1e-2))}")
        print(f"box check passes: {bool(np.all(x >= 0) and np.all(x <= 10))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
