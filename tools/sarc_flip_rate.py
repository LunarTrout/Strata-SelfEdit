"""Flip-rate of the lexical artefact: three neutral vs three original renderings, no labels shown."""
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
SWAPS = [('sarcastic', 'literal'), ('SARCASM', 'STATEMENT'), ('sarcastically', 'literally'), ('sarcasm', 'statement')]
def neutralize(t):
    for a, b in SWAPS:
        t = t.replace(a, b)
    return t
rows = []
for arm, text in (('orig', src['input']), ('neutral', neutralize(src['input']))):
    for rep in range(3):
        prompt = text if rep == 0 else text + f' (restated {rep})'
        ids = lc.prompt(dict(input=prompt))
        r = lc.sample(ids, 512, LAB / f'sflip-{arm}-{rep}.json')
        s = score(r, tgt)
        rows.append((arm, rep, s['normalized'], s['generated']))
        print(arm, rep, s['normalized'], s['generated'], flush=True)
orig = sum(1 for x in rows if x[0] == 'orig' and x[2])
neu = sum(1 for x in rows if x[0] == 'neutral' and x[2])
print('orig_correct', orig, 'neutral_correct', neu)
(LAB / 'sarc-flip-rate.json').write_text(json.dumps(dict(rows=rows), indent=2))