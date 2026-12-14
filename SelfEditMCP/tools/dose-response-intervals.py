"""Report loss-rate intervals for each measured dose so magnitude dependence can be judged.

Usage:  python tools/dose-response-intervals.py [label:k:n ...]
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
    specs = sys.argv[1:] or [
        "coding_alpha+8:1:6",
        "coding_alpha+20:21:46",
        "boolean_all_doses:4:18",
        "ordered_families:34:76",
    ]
    for spec in specs:
        label, losses_text, pairs_text = spec.split(":")
        losses, pairs = int(losses_text), int(pairs_text)
        low, high = wilson(losses, pairs)
        print(f"{label:<20} {losses:>2}/{pairs:<3} rate {losses / pairs:.3f} Wilson [{low:.3f}, {high:.3f}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
