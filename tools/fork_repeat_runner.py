"""Runner for the fork-localized probe with enough repeats (launch only when the engine is idle).

Design derived from measurements: arm sd ~1.0-1.2 logits, effect ~1.05 -> 12 repeats per arm give
SE <= 0.3. Each repeat alternates side order and uses a fresh random control seed. Nothing here
binds an adapter; weights are untouched.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'trials/step-lab'


def design(repeats=12):
    plan = json.loads((LAB / 'dev-fork-plan.json').read_text())
    return dict(case=plan['case'], gold=plan['gold'], tokens=plan['tokens'], layer=plan['layer'],
                position=plan['position'], repeats_per_arm=repeats, arms=['positive', 'negative', 'random', 'sham'],
                required_se=0.3, expected_effect=1.049, expected_arm_sd=1.03)


if __name__ == '__main__':
    print(json.dumps(design(int(sys.argv[1]) if len(sys.argv) > 1 else 12), indent=1))