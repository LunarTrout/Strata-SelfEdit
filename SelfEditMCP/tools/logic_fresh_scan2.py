"""Find genuine bare failures at generous budget on fresh solvable cases (targets for weight transfer)."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score

CASES = [168, 169, 171, 179, 180]
LIM = 1200
rows = {}
for i in CASES:
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        print(i, 'unsolvable'); continue
    r = lc.sample(lc.ids_for(i), LIM, LAB / f'fresh-{i}.json')
    s = score(r, tgt)
    rows[i] = dict(correct=s['normalized'], tokens=s['generated'], budget_hit=s['budget_hit'], last=s['last'])
    print(i, s['normalized'], s['generated'], s['budget_hit'], ascii(s['last'][-40:]), flush=True)
print('correct', sum(v['correct'] for v in rows.values()), 'of', len(rows))
(LAB / 'fresh-scan2.json').write_text(json.dumps(dict(lim=LIM, arms=rows), indent=2))
