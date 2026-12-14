"""Compute how many paired trials each candidate needs before a gain could be distinguished from instability.

Why this exists. The fork we mine flips verdicts between runs, so a single pair cannot support a claim; the number of
pairs is derived from the observed pass rate rather than assumed.

Usage:  python tools/screening-power-for-candidates.py --base-rate 0.33 --candidates 6
"""

from __future__ import annotations

import argparse
import math
import sys


def tail(at_least: int, trials: int, rate: float) -> float:
    total = 0.0
    for wins in range(at_least, trials + 1):
        total += math.comb(trials, wins) * rate ** wins * (1 - rate) ** (trials - wins)
    return total


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-rate", type=float, default=0.33)
    parser.add_argument("--candidates", type=int, default=6)
    options = parser.parse_args()

    print(f"base pass rate {options.base_rate:.2f} across {options.candidates} candidates")
    for pairs in range(2, 13):
        chance = tail(pairs, pairs, options.base_rate)
        print(f"pairs {pairs:>2}: chance all succeed by luck alone {chance:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
