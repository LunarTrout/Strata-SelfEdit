"""Prepare (and optionally launch) a fork-localized self-correction probe on official dev data.

Prediction is written BEFORE any run: the free continuation from the 344-token prefix should name
step 2 as the first mistake; the intervention counts only if it changes that answer, and only when
it exceeds both the same-norm random control and the sham arm across both orderings.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'trials/step-lab'


def prepare(layer=31):
    ids = [int(x) for x in (LAB / 'dev-fork-ws0.tokens').read_text().split(',')]
    plan_path = LAB / 'dev-fork-plan.json'
    prediction = dict(case='word_sorting-0', gold='2', tokens=len(ids), layer=layer,
                      position=len(ids) - 2, criterion='answer_changes_and_beats_random_and_sham_in_both_orders')
    plan_path.write_text(json.dumps(prediction, indent=1))
    return prediction


if __name__ == '__main__':
    print(json.dumps(prepare(int(sys.argv[1]) if len(sys.argv) > 1 else 31), indent=1))