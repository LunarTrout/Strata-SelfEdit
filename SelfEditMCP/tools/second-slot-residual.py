"""Second slot built from the residual of the measured response after the first slot."""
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
tag = 'L19'
src, diffs = [], []
for rec in bank:
    br = rec['branches']
    if tag not in br.get('source', {}).get('files', {}) or tag not in br.get('donor', {}).get('files', {}):
        continue
    src.append(np.asarray(e.snapshot(rec, 'source', tag)[0], float))
    d = np.asarray(e.snapshot(rec, 'donor', tag)[1], float) - np.asarray(e.snapshot(rec, 'source', tag)[1], float)
    if np.linalg.norm(d):
        diffs.append(unit(d))
S = np.stack([unit(x) for x in src])
w = len(S[0])
A = S.T @ S + 1e-2 * np.eye(w)
v1 = unit(np.linalg.solve(A, S.T @ np.ones(len(S))))
u = unit(np.mean(diffs, axis=0))
proj = u * float(u @ v1)
resid = unit(u - proj)
# second slot: input direction that reproduces the residual output on measured inputs
t = resid @ S          # desired residual response coefficients on these inputs
v2 = unit(np.linalg.solve(A, S.T @ t)) if abs(float(t @ t)) > 1e-9 else unit(resid)
print('slot1 shift=%.4f' % float(np.mean(np.abs(S @ v1))))
print('slot2 (residual) shift=%.4f cosine_with_u=%.4f' % (float(np.mean(np.abs(S @ v2))), float(v2 @ u)))
print('combined shift=%.4f vs sum %.4f' % (float(np.mean(np.abs(S @ (v1 + v2)))), float(np.mean(np.abs(S @ v1)) + np.mean(np.abs(S @ v2)))))