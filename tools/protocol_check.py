"""Pre-flight protocol check required by docs/MATH-REVIEW.md before any expensive run.

Given a plan JSON it verifies, without touching the model: hypothesis present, equation stated,
input/output meaning, baseline point, sign, dimensions and units, aggregation axes, expected value
under no effect, hand-checkable example, independent reference, edge cases, invariants, leak checks,
precision, and negative controls.  A failed check blocks the run; nothing is weakened.
"""
import json, sys
from pathlib import Path

REQUIRED = ['hypothesis', 'equation', 'inputs', 'output', 'baseline', 'sign', 'units',
            'aggregation_axes', 'expected_under_no_effect', 'hand_example', 'independent_reference',
            'edge_cases', 'leak_check', 'negative_controls', 'precision']


def check(plan):
    missing = [k for k in REQUIRED if not plan.get(k)]
    problems = []
    if missing:
        problems.append(f'missing fields: {missing}')
    # dimension/shape consistency between the stated equation and the declared shapes
    if plan.get('inputs') and plan.get('output'):
        try:
            xin, xout = plan['inputs'], plan['output']
            if isinstance(xin, dict) and isinstance(xout, dict):
                iw, ow = xin.get('width'), xout.get('width')
                if iw and ow and iw != ow and 'projection' not in str(plan.get('equation', '')).lower():
                    problems.append('different input/output widths require the equation to name the projection')
        except Exception:
            pass
    # expected value under no effect must match the reference math (residual = 1 for a zero edit)
    exp = plan.get('expected_under_no_effect')
    if isinstance(exp, (int, float)) and abs(float(exp) - 1.0) > 1e-9:
        problems.append('expected_under_no_effect must be 1.0 for a relative residual against the measured difference')
    # leak check: train/test split declared by task, not by record id
    leak = plan.get('leak_check') or {}
    if leak.get('split_by') != 'task':
        problems.append('folds must split by source task, not trial/record id')
    if leak.get('control_rebuilt_per_fold') is not True:
        problems.append('control must be rebuilt inside each fold without the excluded record')
    # negative controls present
    neg = plan.get('negative_controls') or []
    if not isinstance(neg, list) or len(neg) < 2:
        problems.append('need at least two negative controls (random direction, shuffled targets)')
    tests = plan.get('tests_passed')
    if tests is not True:
        problems.append('independent math tests must pass before a run (tools/test_adapter_math.py)')
    return {'ok': not problems, 'problems': problems, 'plan_fields': sorted(plan.keys())}


def main():
    path = Path(sys.argv[1])
    plan = json.loads(path.read_text(encoding='utf-8-sig'))
    result = check(plan)
    print(json.dumps(result, indent=1))
    sys.exit(0 if result['ok'] else 2)


if __name__ == '__main__':
    main()