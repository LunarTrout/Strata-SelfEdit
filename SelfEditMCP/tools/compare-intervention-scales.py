"""Compare the relative size of our rank-one weight edit with activation-addition steering reported in papers.

Usage:  python tools/compare-intervention-scales.py
"""

from __future__ import annotations

import sys


def main() -> int:
    # Measured on the resident engine (layer 23, verbatim coding prompt): pre-edit vector norms and
    # normalized projections onto the edit directions.
    rows = [
        ("position 194", 2.9177, -0.0059, 20.0),
        ("position 195", 3.0425, 0.0296, 20.0),
        ("position 196", 3.8855, 0.0416, 20.0),
        ("word_sorting-1 boundary", 3.3511, -0.0112, 20.0),
    ]
    print(f"{'site':<26} {'state norm':>10} {'projection':>10} {'alpha*proj/norm':>16}")
    for name, norm, projection, alpha in rows:
        print(f"{name:<26} {norm:>10.4f} {projection:>10.4f} {abs(alpha) * abs(projection) / norm:>16.4f}")
    print("\nPapers add c*alpha to the residual stream with alpha near one in their scaling; our edits move a")
    print("fraction of the layer output equal to the values above, which is far larger per unit alpha.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
