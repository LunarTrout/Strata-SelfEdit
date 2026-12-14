"""Repeat variance on three cheap BBEH items -> how many repeats a paired verdict needs."""
import sys, json
sys.path.insert(0, 'tools')
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'trials' / 'logic-fork'
import logic_fork as lc
from logic_score import score

cases = {c['id']: c for c in json.loads((ROOT / 'bench/bbeh23.json').read_text(encoding='utf-8-sig'))['cases']}
rows = []
for cid, lim in (('nycc-0', 512), ('sarc_triples-0', 512), ('multistep_arithmetic-0', 1024)):
    tgt = cases[cid]['target']
    ids = lc.prompt(dict(input=cases[cid]['input']))
    for rep in range(3):
        prompt = cases[cid]['input'] if rep == 0 else cases[cid]['input'] + f' (restated {rep})'
        r = lc.sample(lc.prompt(dict(input=prompt)), lim, LAB / f'var3-{cid}-{rep}.json')
        s = score(r, tgt)
        rows.append((cid, rep, s['normalized'], s['generated']))
        print(cid, rep, s['normalized'], s['generated'], flush=True)
(LAB / 'variance-three.json').write_text(json.dumps(dict(rows=rows), indent=2))