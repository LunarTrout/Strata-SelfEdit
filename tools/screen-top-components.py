"""Apply the three controls to the highest-shift components before any run."""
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
rng = np.random.default_rng(11)

comp_rows = []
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
        shift = []
        for rec in bank:
            br = rec['branches']
            if tag not in br.get('source', {}).get('files', {}):
                continue
            x = np.asarray(e.snapshot(rec, 'source', tag)[0], float)
            y = np.asarray(e.snapshot(rec, 'source', tag)[1], float)
            prop = json.load(open(comp['proposal_ref'], encoding='utf-8-sig'))
            a = unit(prop['lefts'][0]); b = unit(prop['rights'][0])
            if np.linalg.norm(y):
                shift.append(float(comp.get('scale', 1.0)) * abs(float(x @ b)) / np.linalg.norm(y))
        if shift:
            comp_rows.append((float(np.mean(shift)), Path(f).stem, comp['layer'], comp['proposal_ref'], tag))

comp_rows.sort(key=lambda r: -r[0])
for rel, adapter, layer, ref, tag in comp_rows[:5]:
    recs = []
    for rec in bank:
        br = rec['branches']
        if tag not in br.get('source', {}).get('files', {}) or tag not in br.get('donor', {}).get('files', {}):
            continue
        diff = np.asarray(e.snapshot(rec, 'donor', tag)[1], float) - np.asarray(e.snapshot(rec, 'source', tag)[1], float)
        prot = np.asarray(e.snapshot(rec, 'protected', tag)[1], float) if 'protected' in br else None
        if np.linalg.norm(diff) and prot is not None:
            recs.append((unit(diff), unit(prot)))
    prop = json.load(open(ref, encoding='utf-8-sig'))
    a = unit(prop['lefts'][0])
    cos = [float(a @ d) for d, _ in recs]
    rnd = [float(unit(rng.standard_normal(len(a))) @ d) for d, _ in recs]
    shuf = [float(a @ recs[(i + 1) % len(recs)][0]) for i in range(len(recs))]
    harm = [float(abs(a @ p)) for _, p in recs]
    print('%s L%d rel=%.3f n=%d cos=%.4f rand=%.4f shuf=%.4f protected_harm=%.4f' % (
        adapter[:8], layer, rel, len(recs), float(np.mean(cos)), float(np.mean(rnd)), float(np.mean(shuf)), float(np.mean(harm))))