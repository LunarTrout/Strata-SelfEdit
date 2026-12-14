"""Report Wilson intervals for each measured task family at the damaging dose.

Usage:  python tools/wilson-for-families.py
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
    families = [("orientation/coding", 21, 46), ("sequencing", 13, 30), ("boolean", 4, 18),
                ("lexical nesting", 0, 19), ("lexical sorting", 5, 47)]
    for label, losses, pairs in families:
        low, high = wilson(losses, pairs)
        print(f"{label:<18} {losses:>3}/{pairs:<3} rate {losses / pairs:.3f} Wilson [{low:.3f}, {high:.3f}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
