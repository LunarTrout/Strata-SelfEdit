"""Repeat the 182 op-choice probe: does naming operations beat the neutral cue? Seeds vary by rep."""
import json, sys
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
import logic_checkpoint as lc
from logic_score import truth, score, data

TARGET = truth(data[182]['input'])
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
ORDER = ['empty', 'opname', 'neutral']
out = {}
for k in range(REPS):
    arms = ORDER if k % 2 == 0 else ORDER[::-1]
    for name in arms:
        rec = json.loads((LAB / 'ledger-182.json').read_text())
        cue = {'empty': '', 'opname': 'For each statement below write the operation you will apply (copy, invert) before any value.\n',
               'neutral': 'Restate each statement, then derive one value per line.\n'}[name]
        extra = lc.TOKENIZER.encode(cue, parse_special=False)
        tag = f'opchoice-rep{k}-{name}'
        r = lc.sample(rec['input'] + extra, 393 - len(extra), LAB / f'{tag}.json')
        s = score(r, TARGET)
        out[tag] = dict(correct=s['correct'], normalized=s['normalized'], tokens=s['generated'])
        print(tag, s['normalized'], s['generated'], flush=True)
(LAB / 'opchoice-reps.json').write_text(json.dumps(dict(target=TARGET, reps=out), indent=2))