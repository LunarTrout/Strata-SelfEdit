"""Compare loss rates across measured doses with Fisher odds and a trend test.

Usage:  python tools/dose-trend-tests.py
"""

from __future__ import annotations

import sys

from scipy.stats import chi2_contingency, fisher_exact


def report(name: str, a: tuple[int, int], b: tuple[int, int]) -> None:
    """Take (losses, pairs) and convert to a 2x2 table of losses and survivors."""
    table = [[a[0], a[1] - a[0]], [b[0], b[1] - b[0]]]
    odds, p = fisher_exact(table)
    print(f"{name:<14} OR {odds:.3f} p {p:.4f}   table {table}")


def main() -> int:
    doses = {"alpha+8": (4, 30), "alpha+11": (6, 23), "alpha+14": (9, 23), "alpha+20": (21, 46)}
    report("8 vs 11", doses["alpha+8"], doses["alpha+11"])
    report("11 vs 14", doses["alpha+11"], doses["alpha+14"])
    report("14 vs 20", doses["alpha+14"], doses["alpha+20"])
    report("8 vs 20", doses["alpha+8"], doses["alpha+20"])
    table = [[losses, pairs - losses] for losses, pairs in doses.values()]
    chi2, p_trend, dof, _ = chi2_contingency(table)
    print(f"trend across four doses: chi2 {chi2:.2f} dof {dof} p {p_trend:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
