"""Screen every stored adapter mechanism with LOO + three controls before any run."""
import glob, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import evolution as e


def unit(v):
    v = np.asarray(v, dtype=np.float64).ravel()
    n = np.linalg.norm(v)
    return v / n if n else v


ids = '2f416d92647512600f5627fc,9f82bc6462b1e604278c1570,b25a78ad19dfe4624258359e,b8f61c4d1e2a3b0601cfe7c2,ba4d46180b868e4ccce81719'.split(',')
bank = e.get_bank(ids, e.g.load(Path('leader.json')))
rng = np.random.default_rng(7)

cache = {}
def vectors(tag):
    if tag in cache:
        return cache[tag]
    out = []
    for rec in bank:
        br = rec['branches']
        if tag not in br.get('source', {}).get('files', {}) or tag not in br.get('donor', {}).get('files', {}):
            continue
        x = unit(e.snapshot(rec, 'source', tag)[0])
        diff = np.asarray(e.snapshot(rec, 'donor', tag)[1], float) - np.asarray(e.snapshot(rec, 'source', tag)[1], float)
        if np.linalg.norm(diff) == 0:
            continue
        out.append((x, unit(diff)))
    cache[tag] = out
    return out


rows = []
for f in glob.glob('adapters/*.json'):
    try:
        spec = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    comps = spec.get('components') or ([spec['components']] if isinstance(spec.get('components'), dict) else [])
    for comp in comps:
        if not isinstance(comp, dict) or 'proposal_ref' not in comp:
            continue
        tag = 'L%d' % comp['layer']
        recs = vectors(tag)
        if len(recs) < 3:
            continue
        prop = json.load(open(comp['proposal_ref'], encoding='utf-8-sig'))
        a = unit(prop['lefts'][0])
        cos_loo, cos_rand, cos_shuf = [], [], []
        for i in range(len(recs)):
            others = [r for j, r in enumerate(recs) if j != i]
            u_i = np.mean([float(unit(a) @ r[1]) for r in others])
            cos_loo.append(u_i)
            cos_rand.append(float(unit(rng.standard_normal(len(a))) @ recs[i][1]))
            cos_shuf.append(float(unit(a) @ recs[(i + 1) % len(recs)][1]))
        rows.append(dict(adapter=Path(f).stem, layer=comp['layer'], n=len(recs),
                         loo=round(float(np.mean(cos_loo)), 4), rand=round(float(np.mean(cos_rand)), 4),
                         shuf=round(float(np.mean(cos_shuf)), 4)))
rows.sort(key=lambda r: -abs(r['loo']))
print('components screened', len(rows))
for r in rows[:6]:
    print(r)