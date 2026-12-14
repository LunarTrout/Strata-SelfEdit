"""Report Wilson intervals for boolean pooled subsets so its ambiguity can be judged.

Usage:  python tools/boolean-ladder-intervals.py
"""

from __future__ import annotations

import sys
from statistics import NormalDist


def wilson(k: int, n: int) -> tuple[float, float]:
    z = NormalDist().inv_cdf(0.975)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return max(0.0, centre - half), min(1.0, centre + half)


def main() -> int:
    for label, losses, pairs in (("boolean plus-dose only", 3, 8),
                                 ("boolean all doses", 4, 18),
                                 ("ordered families", 34, 76)):
        low, high = wilson(losses, pairs)
        print(f"{label:<22} {losses:>2}/{pairs:<3} rate {losses / pairs:.3f} Wilson [{low:.3f}, {high:.3f}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
