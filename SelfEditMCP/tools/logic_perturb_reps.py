"""Deterministic engine -> independence via semantically identical cue rewordings on 182. No labels given."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
import logic_checkpoint as lc
from logic_score import truth, score, data

TARGET = truth(data[182]['input'])
rec = json.loads((LAB / 'ledger-182.json').read_text())
CUES = {
    'v0': '',
    'v1': 'Name the operation (copy or invert) for each statement first, then write its value.\n',
    'v2': 'Go through the statements in order. For each one decide whether it copies or flips, and only then compute the value.\n',
    'v3': 'For every statement below, state the rule you apply before computing anything.\n',
    'v4': 'Restate the statements, choosing copy or invert per link, then derive the values.\n',
}
res = {}
for k, cue in CUES.items():
    extra = lc.TOKENIZER.encode(cue, parse_special=False)
    r = lc.sample(rec['input'] + extra, 393 - len(extra), LAB / f'perturb-182-{k}.json')
    s = score(r, TARGET)
    res[k] = dict(correct=s['normalized'], tokens=s['generated'], last=s['last'][-30:])
    print(k, s['normalized'], s['generated'], flush=True)
print('target', TARGET, 'correct_count', sum(v['correct'] for v in res.values()), '/', len(res))
(LAB / 'perturb-182.json').write_text(json.dumps(dict(target=TARGET, arms=res), indent=2))