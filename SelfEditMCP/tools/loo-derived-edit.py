"""LOO validity of the response-derived edit: controls are random (equal norm) and shuffled targets."""
import sys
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
rng = np.random.default_rng(3)

for tag in ('L19', 'L23', 'L27'):
    recs = []
    for rec in bank:
        br = rec['branches']
        if tag not in br.get('source', {}).get('files', {}) or tag not in br.get('donor', {}).get('files', {}):
            continue
        x = unit(e.snapshot(rec, 'source', tag)[0])
        diff = unit(np.asarray(e.snapshot(rec, 'donor', tag)[1], float) - np.asarray(e.snapshot(rec, 'source', tag)[1], float))
        recs.append((x, diff))
    n = len(recs)
    if n < 2:
        print(tag, 'insufficient')
        continue
    loo, rnd, shuf = [], [], []
    for i in range(n):
        others = [r for j, r in enumerate(recs) if j != i]
        u = unit(np.mean([unit(r[1]) for r in others], axis=0))
        v = unit(np.mean([unit(r[0]) for r in others], axis=0))
        x_i, d_i = recs[i]
        # cosine between predicted displacement direction (u * sign(v.x)) and the measured response
        s = float(v @ x_i)
        loo.append(float(unit(s * u) @ d_i))
        rnd.append(float(unit(rng.standard_normal(len(u))) @ d_i))
        shuf.append(float(unit(s * u) @ unit(recs[(i + 1) % n][1])))
    print('%s n=%d LOO cos=%.4f random=%.4f shuffled=%.4f' % (
        tag, n, float(np.mean(loo)), float(np.mean(rnd)), float(np.mean(shuf))))