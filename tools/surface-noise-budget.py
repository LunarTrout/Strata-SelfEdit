"""Report the surface's completion spread and how large an effect must be to be detectable.

Why this exists. Six pairings tied; knowing the noise makes clear whether ties mean 'no effect' or 'effect below noise'.

Usage:  python tools/surface-noise-budget.py CASE [--delta N]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    case_id = args[0] if args else "regression-2048-move-ws"
    delta = float(sys.argv[sys.argv.index("--delta") + 1]) if "--delta" in sys.argv else 1214.0

    values = []
    for leg_path in sorted((ROOT / "trials").glob(f"*/{case_id}.base.json")):
        try:
            leg = json.loads(leg_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        completion = int((leg.get("usage") or {}).get("completion_tokens") or 0)
        if completion:
            values.append(completion)

    mean = sum(values) / len(values)
    sd = (sum((v - mean) ** 2 for v in values) / max(1, len(values) - 1)) ** 0.5
    print(f"{case_id}: legs={len(values)} mean={mean:.0f} sd={sd:.0f} min={min(values)} max={max(values)}")
    print(f"observed delta of interest: {delta:.0f} tokens ({100 * delta / mean:.1f}% of the mean)")
    # Two-sample comparison: each leg's noise is sd, so a pair difference has spread sd*sqrt(2).
    pair_sd = sd * (2 ** 0.5)
    print(f"pair-difference sd = {pair_sd:.0f}; |delta| is {abs(delta) / pair_sd:.2f} sigma of that")
    for confidence in (1.96, 2.80):
        required = (confidence * pair_sd / abs(delta)) ** 2
        print(f"  pairs per arm for {confidence:.2f}-sigma resolution: {required:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
