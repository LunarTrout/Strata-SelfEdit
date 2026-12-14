"""Is the predicted relative shift linear in alpha on the best slot, and what does protection cost?"""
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
tag = 'L13'
src_x, src_y, prot_x, prot_y = [], [], [], []
for rec in bank:
    br = rec['branches']
    if tag not in br.get('source', {}).get('files', {}):
        continue
    src_x.append(unit(np.asarray(e.snapshot(rec, 'source', tag)[0], float)))
    src_y.append(np.linalg.norm(np.asarray(e.snapshot(rec, 'source', tag)[1], float)))
    if 'protected' in br and tag in br['protected']['files']:
        prot_x.append(unit(np.asarray(e.snapshot(rec, 'protected', tag)[0], float)))
        prot_y.append(np.linalg.norm(np.asarray(e.snapshot(rec, 'protected', tag)[1], float)))
S = np.stack(src_x); P = np.stack(prot_x)
w = S.shape[1]
A = S.T @ S + 1e-2 * (P.T @ P) + 1e-8 * np.eye(w)
v = unit(np.linalg.solve(A, S.T @ np.ones(len(S))))
base_shift = float(np.mean(np.abs(S @ v))) / float(np.mean(src_y))
base_harm = float(np.mean(np.abs(P @ v))) / (float(np.mean(prot_y)) if prot_y else 1.0)
print('alpha=1 rel_shift=%.4f rel_harm=%.4f' % (base_shift, base_harm))
for alpha in (0.5, 2.0, 4.0):
    print('alpha=%.1f rel_shift=%.4f rel_harm=%.4f' % (alpha, alpha * base_shift, alpha * base_harm))
rng = np.random.default_rng(17)
r = unit(rng.standard_normal(w))
print('random control rel_shift=%.4f rel_harm=%.4f' % (
    float(np.mean(np.abs(S @ r))) / float(np.mean(src_y)),
    float(np.mean(np.abs(P @ r))) / (float(np.mean(prot_y)) if prot_y else 1.0)))