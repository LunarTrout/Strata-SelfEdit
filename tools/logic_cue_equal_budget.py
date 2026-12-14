"""Matched comparison of bare vs op-name cue at equal generous budget on fresh solvable cases."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score

CASES = [40, 51, 62, 67, 70, 78]
LIM = 1200
CUE = 'Name the operation (copy or invert) for each statement first, then write its value.\n'
rows = {}
for i in CASES:
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        continue
    ids = lc.ids_for(i)
    for arm, cue in (('bare', ''), ('cue', CUE)):
        extra = lc.TOKENIZER.encode(cue, parse_special=False)
        r = lc.sample(ids + extra, LIM - len(extra), LAB / f'eqbud-{i}-{arm}.json')
        s = score(r, tgt)
        rows[f'{i}-{arm}'] = dict(correct=s['normalized'], tokens=s['generated'], budget_hit=s['budget_hit'])
        print(i, arm, s['normalized'], s['generated'], s['budget_hit'], flush=True)
nb = sum(v['correct'] for k, v in rows.items() if k.endswith('bare'))
nc = sum(v['correct'] for k, v in rows.items() if k.endswith('cue'))
print('equal_budget bare', nb, 'cue', nc, 'of', len(CASES), 'LIM', LIM)
(LAB / 'cue-equal-budget.json').write_text(json.dumps(dict(lim=LIM, arms=rows), indent=2))