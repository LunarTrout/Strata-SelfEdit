"""Relative displacement per adapter on measured inputs: ||dW x|| / ||y||, with the noise scale as reference."""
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
        ratios = []
        for rec in bank:
            br = rec['branches']
            if tag not in br.get('source', {}).get('files', {}):
                continue
            x = np.asarray(e.snapshot(rec, 'source', tag)[0], float)
            y = np.asarray(e.snapshot(rec, 'source', tag)[1], float)
            prop = json.load(open(comp['proposal_ref'], encoding='utf-8-sig'))
            a = unit(prop['lefts'][0]); b = unit(prop['rights'][0])
            shift = float(comp.get('scale', 1.0)) * abs(float(x @ b)) * np.linalg.norm(a)
            ny = np.linalg.norm(y)
            if ny:
                ratios.append(shift / ny)
        if ratios:
            rows.append((Path(f).stem, comp['layer'], round(float(np.mean(ratios)), 4), len(ratios)))
rows.sort(key=lambda r: -r[2])
print('components with captures:', len(rows), 'median=%.4f' % (sorted(r[2] for r in rows)[len(rows) // 2] if rows else 0))
for r in rows[:6]:
    print(r)
print('above 0.20:', sum(1 for r in rows if r[2] >= 0.20), 'above 0.50:', sum(1 for r in rows if r[2] >= 0.50))