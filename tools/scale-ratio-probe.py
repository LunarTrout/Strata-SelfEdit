"""Locate which normalization of a packed edit reaches ~19% of the measured response."""
import hashlib, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import evolution as e
import numpy as np


def factor(c, side, dim):
    h = c[side + '_sha256']
    raw = (ROOT / 'adapters' / 'factors' / (h + '.f32')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h
    return np.frombuffer(raw, '<f4').reshape(c['rank'], c[dim]).astype(float)


def main(aid, tids):
    leader = e.g.load(ROOT / 'leader.json')
    a = e.g.load(ROOT / 'adapters' / (aid + '.json'))
    for c in a['components']:
        L, R = factor(c, 'left', 'output_dim'), factor(c, 'right', 'input_dim')
        lab = 'L%d' % c['layer']
        for d in e.get_bank(tids.split(','), leader):
            x, b = e.snapshot(d, 'source', lab)
            _, v = e.snapshot(d, 'donor', lab)
            y = v.astype(float) - b.astype(float)
            delta = (x.astype(float) @ R.T) @ L
            print(d['trial_id'][:8], lab,
                  'pred/gap=%.6f' % (np.linalg.norm(delta) / np.linalg.norm(y)),
                  'pred/in=%.4f' % (np.linalg.norm(delta) / np.linalg.norm(x)),
                  'cos=%.4f' % (float(delta @ y) / (np.linalg.norm(delta) * np.linalg.norm(y))),
                  'L_norm=%.4f' % np.linalg.norm(L), 'R_norm=%.4f' % np.linalg.norm(R))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])