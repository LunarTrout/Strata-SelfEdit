"""Per-layer predicted shift of the ridge mechanism, to choose one slot honestly."""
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
rows = []
for layer in range(40):
    tag = 'L%d' % layer
    src, prot, diffs = [], [], []
    for rec in bank:
        br = rec['branches']
        if tag not in br.get('source', {}).get('files', {}):
            continue
        x = np.asarray(e.snapshot(rec, 'source', tag)[0], float)
        y = np.asarray(e.snapshot(rec, 'source', tag)[1], float)
        src.append((unit(x), np.linalg.norm(y)))
        if 'protected' in br and tag in br['protected']['files']:
            prot.append(unit(np.asarray(e.snapshot(rec, 'protected', tag)[0], float)))
        if 'donor' in br and tag in br['donor']['files']:
            d = np.asarray(e.snapshot(rec, 'donor', tag)[1], float) - y
            if np.linalg.norm(d):
                diffs.append(unit(d))
    if len(src) < 3 or not diffs:
        continue
    S = np.stack([s[0] for s in src])
    P = np.stack(prot) if prot else np.zeros((1, S.shape[1]))
    w = S.shape[1]
    A = S.T @ S + 1e-2 * (P.T @ P) + 1e-8 * np.eye(w)
    v = unit(np.linalg.solve(A, S.T @ np.ones(len(S))))
    shift = float(np.mean(np.abs(S @ v))) / float(np.mean([n for _, n in src]))
    rows.append((layer, round(shift, 4), len(prot), len(diffs)))
rows.sort(key=lambda r: -r[1])
print('layers with captures:', len(rows))
for r in rows[:6]:
    print('  L%d rel_shift=%.4f n_prot=%d n_diff=%d' % r)