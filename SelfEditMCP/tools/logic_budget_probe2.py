"""Is the bare failure a budget cutoff? Same fresh cases with larger limit, no cue."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score

for i in (167, 169):
    tgt = truth(DATA[i]['input'])
    ids = lc.ids_for(i)
    for lim in (1600, 2400):
        r = lc.sample(ids, lim, LAB / f'budget-{i}-{lim}.json')
        s = score(r, tgt)
        print(i, lim, s['correct'], s['normalized'], s['generated'], s['budget_hit'], ascii(s['last']), flush=True)
