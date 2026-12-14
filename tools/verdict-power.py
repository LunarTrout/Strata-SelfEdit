"""Size the sample needed to notice a pass-rate drop on cases whose verdicts are stable enough to compare.

Why this exists. Token deltas on the workspace surface sit far below noise, so comparisons must use verdicts; knowing
the sample size for a given drop keeps future trials from being read as evidence they cannot carry.

Usage:  python tools/verdict-power.py P_BASE [--drop 0.2] [--power 0.8]
"""

from __future__ import annotations

import sys

from scipy import stats


def main() -> int:
    base = float(sys.argv[1]) if len(sys.argv) > 1 else 0.7
    drop = float(sys.argv[sys.argv.index("--drop") + 1]) if "--drop" in sys.argv else 0.2
    power = float(sys.argv[sys.argv.index("--power") + 1]) if "--power" in sys.argv else 0.8
    other = max(0.0, base - drop)
    z_alpha = stats.norm.ppf(1 - 0.05 / 2)
    z_beta = stats.norm.ppf(power)
    pooled = (base + other) / 2
    per_arm = ((z_alpha * (2 * pooled * (1 - pooled)) ** 0.5 +
                z_beta * (base * (1 - base) + other * (1 - other)) ** 0.5) ** 2) / (base - other) ** 2
    print(f"base pass rate {base:.2f} vs {other:.2f} (drop {drop:.2f}) at power {power:.2f}: "
          f"{per_arm:.0f} pairs per arm")
    for smaller in (0.3, 0.4, 0.5):
        alt = max(0.0, base - smaller)
        n = ((z_alpha * (2 * ((base + alt) / 2) * (1 - (base + alt) / 2)) ** 0.5 +
              z_beta * (base * (1 - base) + alt * (1 - alt)) ** 0.5) ** 2) / (base - alt) ** 2
        print(f"  drop {smaller:.2f} -> {n:.0f} pairs per arm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
