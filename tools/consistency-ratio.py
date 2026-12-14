"""Ratio criterion for candidate directions from make_direction norms (no generation).

Usage: python tools/consistency-ratio.py <opposite_pooled> <within_pooled_a> [within_pooled_b ...]
Prints ratio opposite/within per control, median ratio, and verdict.
Rule (lesson 75 + 77): reject if pooled < pairs (incoherent); confirm only if
opposite_pooled > max(within controls) i.e. ratio > 1 vs every within-class control.
"""
import json
import sys


def main() -> None:
    nums = [float(x) for x in sys.argv[1:]]
    if len(nums) < 2:
        print("need >= 2 numbers")
        return
    opp, controls = nums[0], nums[1:]
    ratios = {c: round(opp / c, 4) for c in controls}
    median_ratio = sorted(ratios.values())[len(ratios) // 2]
    if opp <= min(controls):
        verdict = "REJECT_incoherent_or_no_signal"
    elif any(v <= 1.0 for v in ratios.values()):
        verdict = "REJECT_within_class_dominates"
    else:
        verdict = "PASS_consistent"
    print(json.dumps({"opposite_pooled": opp,
                      "within_controls": controls,
                      "ratios": ratios,
                      "median_ratio": median_ratio,
                      "verdict": verdict}, indent=2))


if __name__ == "__main__":
    main()