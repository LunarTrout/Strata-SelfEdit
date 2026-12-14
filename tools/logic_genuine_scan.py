"""Find a case that still fails with sufficient budget (2400) - the only valid weight-transfer target."""
import sys, json
sys.path.insert(0, 'tools')
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score

for i in (185, 186, 188, 197):
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        print(i, 'unsolvable'); continue
    r = lc.sample(lc.ids_for(i), 2400, LAB / f'gen-{i}.json')
    s = score(r, tgt)
    print(i, s['correct'], s['generated'], s['budget_hit'], flush=True)