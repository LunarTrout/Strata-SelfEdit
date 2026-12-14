"""Ridge trade-off between desired shift and protected disturbance, scanned over lambda (offline)."""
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
src, prot = [], []
for rec in bank:
    br = rec['branches']
    for role, acc in (('source', src), ('protected', prot)):
        if tag in br.get(role, {}).get('files', {}):
            acc.append(np.asarray(e.snapshot(rec, role, tag)[0], float))
S = np.stack([unit(x) for x in src])
P = np.stack([unit(x) for x in prot])
w = len(S[0])
target = np.ones(len(S))
for lam in (1e-6, 1e-3, 1e-2, 1e-1, 1.0, 10.0):
    A = S.T @ S + lam * (P.T @ P) + 1e-8 * np.eye(w)
    v = np.linalg.solve(A, S.T @ target)
    v = unit(v)
    shift = float(np.mean(np.abs(S @ v)))
    harm = float(np.mean(np.abs(P @ v)))
    print('lambda=%.0e shift=%.4f protected_harm=%.4f' % (lam, shift, harm))
rng = np.random.default_rng(9)
r = unit(rng.standard_normal(w))
print('random control: shift=%.4f harm=%.4f' % (float(np.mean(np.abs(S @ r))), float(np.mean(np.abs(P @ r)))))