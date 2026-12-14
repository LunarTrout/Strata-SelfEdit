"""Does a concision cue keep accuracy while cutting tokens? Fresh solvable cases, equal budget 1200."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score

CASES = [40, 51, 62, 70, 91]
LIM = 1200
CUE = 'Work through the statements briefly and end with the three answers on one line.\n'
rows = {}
for i in CASES:
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        continue
    extra = lc.TOKENIZER.encode(CUE, parse_special=False)
    r = lc.sample(lc.ids_for(i) + extra, LIM - len(extra), LAB / f'concise-{i}.json')
    s = score(r, tgt)
    rows[i] = dict(correct=s['normalized'], tokens=s['generated'])
    print(i, s['normalized'], s['generated'], flush=True)
print('correct', sum(v['correct'] for v in rows.values()), 'of', len(rows), 'median_tokens',
      sorted(v['tokens'] for v in rows.values())[len(rows) // 2])
(LAB / 'concision.json').write_text(json.dumps(dict(lim=LIM, arms=rows), indent=2))