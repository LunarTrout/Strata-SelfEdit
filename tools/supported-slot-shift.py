"""Predicted relative shift for the engine's factored slots only."""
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
slots = [int(x) for x in sys.argv[1].split(',')]
for layer in slots:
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
        print('L%d insufficient captures' % layer)
        continue
    S = np.stack(src_x)
    P = np.stack(prot_x) if prot_x else np.zeros((1, S.shape[1]))
    A = S.T @ S + 1e-2 * (P.T @ P) + 1e-8 * np.eye(S.shape[1])
    v = unit(np.linalg.solve(A, S.T @ np.ones(len(S))))
    rel = float(np.mean(np.abs(S @ v))) / float(np.mean(src_y))
    print('L%d rel_shift=%.4f rel_harm=%.4f' % (layer, rel, float(np.mean(np.abs(P @ v))) / max(float(np.mean(src_y)), 1e-9)))