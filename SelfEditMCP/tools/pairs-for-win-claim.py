"""Compute how many pairs a small win count needs before it exceeds spontaneous flipping.

Usage:  python tools/pairs-for-win-claim.py [--wins 2] [--null-rate 0.05]
"""

from __future__ import annotations

import argparse
import sys
from math import comb


def tail_at_least(k: int, n: int, p: float) -> float:
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wins", type=int, default=2)
    parser.add_argument("--null-rate", type=float, default=0.05)
    options = parser.parse_args()

    for pairs in range(6, 97, 6):
        observed_rate = options.wins / pairs
        probability = tail_at_least(options.wins, pairs, options.null_rate)
        print(f"pairs {pairs:>3} rate {observed_rate:.3f} P(>= {options.wins} wins) {probability:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
