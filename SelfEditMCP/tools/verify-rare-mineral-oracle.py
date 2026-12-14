"""Settle whether the rare-mineral oracle is satisfiable here, using the same route its reference solution takes.

Why this exists. The committed leg failed only on gradient norm (294.18 against 1e-4). Before calling that a
capability failure, two things must be known: cvxpy is installed, and a hard-constrained solve followed by Adam
polishing actually reaches the threshold. This mirrors solution.sh's arithmetic without touching the repository.

Usage:  python tools/verify-rare-mineral-oracle.py [--iterations 3000]
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "bench" / "external" / "terminal-bench-1" / "original-tasks" / "rare-mineral-allocation" / "tests"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=5000)
    args = parser.parse_args()

    try:
        import cvxpy as cp
    except ImportError as exc:
        print(f"cvxpy unavailable: {exc}")
        return 1
    print(f"cvxpy present: version {getattr(cp, '__version__', '?')}")

    p = np.load(FIXTURES / "p.npy")
    q = np.load(FIXTURES / "q.npy")
    n = len(p)

    x = cp.Variable(n)
    objective = cp.Minimize(cp.sum(cp.power(x, 4)) + cp.sum(cp.multiply(p, x) ** 2)
                            + cp.square(cp.sum(cp.multiply(q, x))) + cp.sum_squares(x))
    problem = cp.Problem(objective, [cp.sum(x) == 500, x >= 0, x <= 10])
    problem.solve()
    x_val = np.array(x.value, dtype=float).copy()
    core = float(np.sum(x_val**4) + np.dot(p**2, x_val**2) + float(np.dot(q, x_val))**2 + float(np.dot(x_val, x_val)))
    print(f"solve status={problem.status} sum={float(np.sum(x_val)):.6f} objective={core:.6f}")

    def relu(v):
        return np.maximum(0, v)

    m = np.zeros_like(x_val)
    v = np.zeros_like(x_val)
    best = float("inf")
    for step in range(1, args.iterations + 1):
        grad = (4 * x_val**3 + 2 * (p**2) * x_val + 2 * float(np.dot(q, x_val)) * q + 2 * x_val
                + 2 * 500 * (float(np.sum(x_val)) - 500) * np.ones_like(x_val)
                + 2 * 500 * relu(x_val - 10) - 2 * 500 * relu(-x_val))
        norm = float(np.linalg.norm(grad))
        best = min(best, norm)
        if norm < 1e-4:
            print(f"converged at iteration {step}: lag_norm={norm:.3e} sum={float(np.sum(x_val)):.6f}")
            return 0
        m = 0.9 * m + 0.1 * grad
        v = 0.999 * v + 0.001 * (grad**2)
        x_val = x_val - 0.005 * (m / (1 - 0.9**step)) / (np.sqrt(v / (1 - 0.999**step)) + 1e-8)

    print(f"did not converge in {args.iterations} iterations; best lag_norm={best:.3e}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
