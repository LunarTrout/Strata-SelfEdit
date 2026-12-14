"""Equal-budget check: does the structured chain beat bare at the same 500-token cap?"""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score

CASES = [0, 17, 19, 50, 120, 144]
rows = {}
for i in CASES:
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        continue
    rec = json.loads((LAB / f'ledger-{i}.json').read_text())
    r = lc.sample(rec['input'], rec['limit'], LAB / f'eq500-{i}-ledger.json')
    s = score(r, tgt)
    rows[f'{i}-ledger'] = dict(correct=s['normalized'], tokens=s['generated'])
    print(i, 'ledger', s['normalized'], s['generated'], flush=True)
print('ledger_correct', sum(v['correct'] for v in rows.values()), 'of', len(rows))
(LAB / 'ledger-equal-budget.json').write_text(json.dumps(rows, indent=2))