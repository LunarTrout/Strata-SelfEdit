"""Compute how few pairs suffice to declare damage at a given rate against a low baseline.

Usage:  python tools/pairs-needed-for-significance.py [--rate 0.43] [--baseline 0.0625]
"""

from __future__ import annotations

import sys
from math import comb


def tail(k: int, n: int, p: float) -> float:
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def main() -> int:
    rate = 0.43
    baseline = 0.0625
    if "--rate" in sys.argv:
        rate = float(sys.argv[sys.argv.index("--rate") + 1])
    if "--baseline" in sys.argv:
        baseline = float(sys.argv[sys.argv.index("--baseline") + 1])

    for n in range(4, 61):
        k = max(1, int(round(n * rate)))
        if tail(k, n, baseline) < 0.05:
            print(f"at rate {rate:.2f}: {n} pairs with {k} losses give P = {tail(k, n, baseline):.4f} (< 0.05)")
            break
    else:
        print("no sample below 60 reaches significance")
    return 0


if __name__ == "__main__":
    sys.exit(main())
