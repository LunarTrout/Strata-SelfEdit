"""Sensitivity to opposite small interventions and to seed noise, on identical inputs."""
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
lam = 1e-2
A = S.T @ S + lam * (P.T @ P) + 1e-8 * np.eye(w)
base = unit(np.linalg.solve(A, S.T @ np.ones(len(S))))
print('base shift=%.4f protected=%.4f' % (float(np.mean(np.abs(S @ base))), float(np.mean(np.abs(P @ base)))))
for seed in range(5):
    rng = np.random.default_rng(seed)
    pert = unit(base + 0.05 * unit(rng.standard_normal(w)))
    print('seed=%d shift=%.4f protected=%.4f delta_vs_base=%.4f' % (
        seed, float(np.mean(np.abs(S @ pert))), float(np.mean(np.abs(P @ pert))),
        float(np.mean(np.abs(S @ pert)) - np.mean(np.abs(S @ base)))))
print('opposite (-v) shift=%.4f (antisymmetry check)' % float(np.mean(np.abs(S @ -base))))