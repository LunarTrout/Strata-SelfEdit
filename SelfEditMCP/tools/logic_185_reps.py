"""Is 185 a stable genuine failure? Paraphrase-prefix repeats at budget 2400, gold not shown."""
import sys, json
sys.path.insert(0, 'tools')
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = json.loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score

tgt = truth(DATA[185]['input'])
ids = lc.ids_for(185)
VARIANTS = ['',
            ' Work through the listed facts one by one.\n',
            ' Some facts are direct statements; some are claims about others.\n',
            ' Note which locations have explicit given facts.\n']
res = []
for i, v in enumerate(VARIANTS):
    extra = lc.TOKENIZER.encode(v, parse_special=False) if v else []
    r = lc.sample(ids + extra, 2400 - len(extra), LAB / f'gen-185-v{i}.json')
    s = score(r, tgt)
    res.append(dict(v=i, correct=s['correct'], tokens=s['generated']))
    print(i, s['correct'], s['generated'], flush=True)
print('correct', sum(x['correct'] for x in res), 'of', len(res))
(LAB / 'gen-185-reps.json').write_text(json.dumps(dict(gold_len=len(tgt), arms=res), indent=2))