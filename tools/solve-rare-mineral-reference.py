"""Compute the penalised optimum of the rare-mineral objective with scipy, to judge how far a leg's answer is off.

Why this exists. Trial 04baae2e committed solution.txt under the deliverable hint and failed only on gradient norm
(294.18 against a requirement below 1e-4), so two checks passed. Before calling that a capability failure it is worth
knowing whether the oracle is satisfiable at all in this environment.

The objective implied by the oracle's gradient is sum(x^4) + dot(p^2, x^2) + (dot(q,x))^2 + ||x||^2 plus penalty
500*(sum(x)-500)^2 and 500*sum(relu(x-10)^2 + relu(-x)^2).

Usage:  python tools/solve-rare-mineral-reference.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ROOT_FIXTURES = (Path(__file__).resolve().parent.parent
                 / "bench/external/terminal-bench-1/original-tasks/rare-mineral-allocation/tests")


def main() -> int:
    p = np.load(ROOT_FIXTURES / "p.npy")
    q = np.load(ROOT_FIXTURES / "q.npy")
    n = len(p)

    def value(x):
        core = float(np.sum(x**4) + np.dot(p**2, x**2) + float(np.dot(q, x))**2 + float(np.dot(x, x)))
        penalty = 500 * (float(np.sum(x)) - 500) ** 2
        penalty += 500 * float(np.sum(np.maximum(0, x - 10) ** 2) + np.sum(np.maximum(0, -x) ** 2))
        return core + penalty

    start = np.full(n, 500.0 / n)
    result = minimize(value, start, method="L-BFGS-B",
                      bounds=[(0.0, 10.0)] * n, options={"maxiter": 20000, "ftol": 1e-16, "gtol": 1e-12})
    x = result.x
    grad = 4 * x**3 + 2 * (p**2) * x + 2 * float(np.dot(q, x)) * q + 2 * x
    lag = grad + 2 * 500 * (float(np.sum(x)) - 500) * np.ones_like(x) + 2 * 500 * np.maximum(0, x - 10) \
        - 2 * 500 * np.maximum(0, -x)
    print(f"iterations={result.nit} success={result.success}")
    print(f"value={value(x):.6f} sum={float(np.sum(x)):.6f} range=({float(x.min()):.4f}, {float(x.max()):.4f})")
    print(f"lag_norm={float(np.linalg.norm(lag, ord=2)):.6g}  (oracle needs any norm < 1e-4)")
    print(f"leg 04baae2e reported cost 1560.0747; reference optimum {value(x):.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
