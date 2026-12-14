"""Does the op-name cue transfer to fresh solvable web-of-lies cases (not used for tuning)?"""
import json, re
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score

CASES = [40, 51, 62, 67, 70, 78]
CUE = 'Name the operation (copy or invert) for each statement first, then write its value.\n'
rows = {}
for i in CASES:
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        print(i, 'unsolvable'); continue
    ids = lc.ids_for(i)
    for arm, cue in (('bare', ''), ('cue', CUE)):
        extra = lc.TOKENIZER.encode(cue, parse_special=False)
        r = lc.sample(ids + extra, 500 - len(extra), LAB / f'cue-xfer-{i}-{arm}.json')
        s = score(r, tgt)
        rows[f'{i}-{arm}'] = dict(correct=s['normalized'], tokens=s['generated'])
        print(i, arm, s['normalized'], s['generated'], flush=True)
n_bare = sum(v['correct'] for k, v in rows.items() if k.endswith('bare'))
n_cue = sum(v['correct'] for k, v in rows.items() if k.endswith('cue'))
print('bare', n_bare, 'cue', n_cue, 'of', len(CASES))
(LAB / 'cue-xfer.json').write_text(json.dumps(rows, indent=2))