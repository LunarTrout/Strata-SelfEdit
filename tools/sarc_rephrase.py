"""Execution-vs-choice probe: neutral restatements of the same SARC item, no new information, no labels."""
import sys, json
sys.path.insert(0, 'tools')
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'trials' / 'logic-fork'
import logic_fork as lc
from logic_score import score

cases = {c['id']: c for c in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases']}
src = cases['sarc_triples-0']
tgt = src['target']
txt = src['input']
NEUTRAL = txt.replace('sarcastic', 'literal').replace('SARCASM', 'STATEMENT')
rows = []
for name, prompt in [('orig', txt), ('neutral', NEUTRAL)]:
    ids = lc.prompt(dict(input=prompt))
    r = lc.sample(ids, 512 - len(lc.TOKENIZER.encode('', parse_special=False)), LAB / f'srephrase-{name}.json')
    s = score(r, tgt)
    rows.append((name, s['normalized'], s['generated']))
    print(name, s['normalized'], s['generated'], flush=True)
print('changed_text', NEUTRAL != txt)
(LAB / 'sarc-rephrase.json').write_text(json.dumps(dict(rows=rows), indent=2))