"""Do two rank-1 edits on one slot compose linearly, or does the second cancel the first?"""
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
src = []
for rec in bank:
    br = rec['branches']
    if tag in br.get('source', {}).get('files', {}):
        src.append(np.asarray(e.snapshot(rec, 'source', tag)[0], float))
S = np.stack([unit(x) for x in src])
w = len(S[0])
A = S.T @ S + 1e-2 * np.eye(w)
v1 = unit(np.linalg.solve(A, S.T @ np.ones(len(S))))
rng = np.random.default_rng(13)
v2 = unit(rng.standard_normal(w)); v2 = unit(v2 - v1 * float(v1 @ v2))
for alpha in (0.5, 1.0):
    s_single = float(np.mean(np.abs(alpha * (S @ v1))))
    s_second = float(np.mean(np.abs(alpha * (S @ v2))))
    s_both = float(np.mean(np.abs(alpha * (S @ (v1 + v2))))
    )
    print('alpha=%.1f single1=%.4f single2=%.4f composed=%.4f ratio_vs_sum=%.3f' % (
        alpha, s_single, s_second, s_both, s_both / (s_single + s_second)))