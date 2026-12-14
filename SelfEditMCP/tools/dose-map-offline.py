"""Per-slot predicted contribution in absolute l2 units and the alpha needed to match measured drift."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import evolution as e


def unit(v):
    v = np.asarray(v, dtype=np.float64).ravel()
    n = np.linalg.norm(v)
    return v / n if n else v


drift = float(sys.argv[1]) if len(sys.argv) > 1 else 2.9222
ids = '2f416d92647512600f5627fc,9f82bc6462b1e604278c1570,b25a78ad19dfe4624258359e'.split(',')
bank = e.get_bank(ids, e.g.load(Path('leader.json')))
rows = []
for layer in range(40):
    tag = 'L%d' % layer
    src_x, src_y, prot_x = [], [], []
    for rec in bank:
        br = rec['branches']
        if tag not in br.get('source', {}).get('files', {}):
            continue
        src_x.append(unit(np.asarray(e.snapshot(rec, 'source', tag)[0], float)))
        src_y.append(float(np.linalg.norm(np.asarray(e.snapshot(rec, 'source', tag)[1], float))))
        if 'protected' in br and tag in br['protected']['files']:
            prot_x.append(unit(np.asarray(e.snapshot(rec, 'protected', tag)[0], float)))
    if len(src_x) < 3:
        continue
    S = np.stack(src_x); P = np.stack(prot_x) if prot_x else np.zeros((1, S.shape[1]))
    A = S.T @ S + 1e-2 * (P.T @ P) + 1e-8 * np.eye(S.shape[1])
    v = unit(np.linalg.solve(A, S.T @ np.ones(len(S))))
    per_alpha = float(np.mean(np.abs(S @ v)))
    rows.append((layer, per_alpha, drift / per_alpha if per_alpha else None))
rows.sort(key=lambda r: -r[1])
print('slots:', len(rows), 'reference drift %.3f' % drift)
for l, pa, alpha in rows[:8]:
    print('  L%-3d contribution_per_alpha=%.4f  alpha_for_drift=%s' % (l, pa, ('%.2f' % alpha) if alpha else 'n/a'))