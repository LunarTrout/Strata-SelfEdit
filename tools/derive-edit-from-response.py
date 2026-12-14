"""Derive a rank-1 edit from the measured response and predict its effect against equal-norm controls."""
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
rng = np.random.default_rng(2)

for tag in ('L19', 'L23', 'L27', 'L31'):
    diffs, inputs = [], []
    for rec in bank:
        br = rec['branches']
        if tag not in br.get('source', {}).get('files', {}) or tag not in br.get('donor', {}).get('files', {}):
            continue
        x = np.asarray(e.snapshot(rec, 'source', tag)[0], float)
        y_src = np.asarray(e.snapshot(rec, 'source', tag)[1], float)
        y_don = np.asarray(e.snapshot(rec, 'donor', tag)[1], float)
        if np.linalg.norm(y_don - y_src) == 0:
            continue
        diffs.append(unit(y_don - y_src))
        inputs.append(x / np.linalg.norm(x))
    if len(diffs) < 2:
        print(tag, 'insufficient records')
        continue
    u = unit(np.mean(diffs, axis=0))
    v = unit(np.mean(inputs, axis=0))
    alpha = 1.0
    # edit acts on the input->output matrix: dW = alpha * u v^T, so displacement = alpha*(v.x)*u
    pred = [alpha * abs(float(v @ unit(x))) for x in inputs]
    rand_u = unit(rng.standard_normal(len(u)))
    rand_v = unit(rng.standard_normal(len(v)))
    ctl = [alpha * abs(float(rand_v @ unit(x))) for x in inputs]
    print('%s n=%d mean |pred|=%.4f mean random control=%.4f Frobenius=%.4f' % (
        tag, len(inputs), float(np.mean(pred)), float(np.mean(ctl)), float(alpha * np.linalg.norm(u) * np.linalg.norm(v))))