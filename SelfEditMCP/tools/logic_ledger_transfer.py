"""Does the structured chain cue transfer to fresh cases at equal small budget? No labels given."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score

CASES = [91, 99, 109]
LIM = 500
CUE = ('Derive one line per statement as "speaker: true" or "speaker: false", then answer in question order.\n')
rows = {}
for i in CASES:
    try:
        tgt = truth(DATA[i]['input'])
    except AssertionError:
        continue
    extra = lc.TOKENIZER.encode(CUE, parse_special=False)
    r = lc.sample(lc.ids_for(i) + extra, LIM - len(extra), LAB / f'ledger-xfer-{i}.json')
    s = score(r, tgt)
    rows[i] = dict(correct=s['normalized'], tokens=s['generated'])
    print(i, s['normalized'], s['generated'], flush=True)
print('correct', sum(v['correct'] for v in rows.values()), 'of', len(rows))
(LAB / 'ledger-transfer.json').write_text(json.dumps(dict(lim=LIM, arms=rows), indent=2))