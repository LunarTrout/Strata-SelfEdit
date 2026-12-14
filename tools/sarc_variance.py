"""Quantify verdict variance on the cheapest failing case via paraphrase prefixes (no labels shown)."""
import sys, json
sys.path.insert(0, 'tools')
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'trials' / 'logic-fork'
import logic_fork as lc
from logic_score import score

cases = {c['id']: c for c in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases']}
ids = lc.prompt(dict(input=cases['sarc_triples-0']['input']))
tgt = cases['sarc_triples-0']['target']
VAR = ['', ' Think step by step.\n', ' Answer with exactly three values.\n', ' Be careful with negation.\n', ' Use the quoted statements only.\n']
rows = []
for i, v in enumerate(VAR):
    extra = lc.TOKENIZER.encode(v, parse_special=False) if v else []
    r = lc.sample(ids + extra, 512 - len(extra), LAB / f'svar-{i}.json')
    s = score(r, tgt)
    rows.append((i, s['normalized'], s['generated']))
    print(i, s['normalized'], s['generated'], flush=True)
print('correct', sum(1 for x in rows if x[1]), 'of', len(rows))
(LAB / 'sarc-variance.json').write_text(json.dumps(dict(rows=rows), indent=2))