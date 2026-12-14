"""Does the packed-factor prediction carry the SIGN of the measured response? Counterexample test."""
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import evolution as e
import numpy as np


def factor(c, side, dim):
    h = c[side + '_sha256']
    raw = (ROOT / 'adapters' / 'factors' / (h + '.f32')).read_bytes()
    if hashlib.sha256(raw).hexdigest() != h:
        raise ValueError('bad factor digest')
    return np.frombuffer(raw, '<f4').reshape(c['rank'], c[dim]).astype(float)


def signs(aid, tids):
    leader = e.g.load(ROOT / 'leader.json')
    a = e.g.load(ROOT / 'adapters' / (aid + '.json'))
    out = []
    for c in a['components']:
        L, R = factor(c, 'left', 'output_dim'), factor(c, 'right', 'input_dim')
        label = 'L%d' % c['layer']
        for d in e.get_bank(tids, leader):
            br = d['branches']
            if label not in br.get('source', {}).get('files', {}) or label not in br.get('donor', {}).get('files', {}):
                continue
            x, b = e.snapshot(d, 'source', label)
            _, v = e.snapshot(d, 'donor', label)
            y = v.astype(float) - b.astype(float)
            delta = ((x.astype(float) @ R.T) @ L) * float(c.get('scale', 1.0))
            nd, ny = np.linalg.norm(delta), np.linalg.norm(y)
            if nd and ny:
                out.append(dict(adapter=aid, layer=c['layer'], trial=d['trial_id'],
                                pred=nd, gap=ny, align=float(delta @ y / (nd * ny))))
    return out


if __name__ == '__main__':
    rows = []
    for aid in sys.argv[1].split(','):
        rows += signs(aid, sys.argv[2].split(','))
    agree = sum(1 for r in rows if r['align'] > 0)
    print(json.dumps({'n': len(rows), 'positive_align': agree,
                      'fraction': (agree / len(rows)) if rows else None,
                      'mean_abs_align': float(np.mean([abs(r['align']) for r in rows])) if rows else None,
                      'rows': rows}, indent=1, allow_nan=False))