"""Offline necessary-condition filter: how much does each component disturb protected inputs?"""
import glob, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import evolution as e


def unit(v):
    v = np.asarray(v, dtype=np.float64).ravel()
    n = np.linalg.norm(v)
    return v / n if n else v


ids = '2f416d92647512600f5627fc,9f82bc6462b1e604278c1570,b25a78ad19dfe4624258359e'.split(',')
bank = e.get_bank(ids, e.g.load(Path('leader.json')))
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
        harm, ref = [], []
        for rec in bank:
            br = rec['branches']
            if tag not in br.get('protected', {}).get('files', {}):
                continue
            x = np.asarray(e.snapshot(rec, 'protected', tag)[0], float)
            y = np.asarray(e.snapshot(rec, 'protected', tag)[1], float)
            prop = json.load(open(comp['proposal_ref'], encoding='utf-8-sig'))
            a = unit(prop['lefts'][0]); b = unit(prop['rights'][0])
            if np.linalg.norm(y):
                harm.append(float(comp.get('scale', 1.0)) * abs(float(x @ b)) / np.linalg.norm(y))
        if harm:
            rows.append((float(np.mean(harm)), Path(f).stem, comp['layer'], len(harm)))
rows.sort()
vals = [r[0] for r in rows]
print('components with protected captures:', len(rows), 'median harm=%.4f' % (vals[len(vals) // 2] if vals else 0))
print('harm < 0.05:', sum(1 for v in vals if v < 0.05), '< 0.10:', sum(1 for v in vals if v < 0.10))
for r in rows[:5]:
    print('  %.4f %s L%d n=%d' % r)