"""Test whether an observed count of losses exceeds what the baseline rate predicts.

Why this exists. Confirmed regression should rest on more than a ratio; a binomial tail says how surprising it is.

Usage:  python tools/binomial-check-for-losses.py --observed 17 --trials 32 --rate 0.05
"""

from __future__ import annotations

import argparse
import sys
from math import comb


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observed", type=int, default=17)
    parser.add_argument("--trials", type=int, default=32)
    parser.add_argument("--rate", type=float, default=0.05, help="expected loss rate without the edit")
    options = parser.parse_args(sys.argv[1:])

    tail = sum(comb(options.trials, k) * options.rate ** k * (1 - options.rate) ** (options.trials - k)
               for k in range(options.observed, options.trials + 1))
    expected = options.trials * options.rate
    print(f"observed {options.observed} losses in {options.trials} pairs; expected {expected:.1f} at rate {options.rate}")
    print(f"binomial upper tail P(X >= {options.observed}) = {tail:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
