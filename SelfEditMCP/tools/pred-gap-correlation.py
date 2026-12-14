"""Does packed-factor prediction rank adapters in the same order as measured responses?"""
import hashlib, json, sys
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


def pairs(aid, tids):
    leader = e.g.load(ROOT / 'leader.json')
    a = e.g.load(ROOT / 'adapters' / (aid + '.json'))
    out = []
    for c in a['components']:
        L, R = factor(c, 'left', 'output_dim'), factor(c, 'right', 'input_dim')
        lab = 'L%d' % c['layer']
        for d in e.get_bank(tids.split(','), leader):
            br = d['branches']
            if lab not in br.get('source', {}).get('files', {}) or lab not in br.get('donor', {}).get('files', {}):
                continue
            x, b = e.snapshot(d, 'source', lab)
            _, v = e.snapshot(d, 'donor', lab)
            delta = (x.astype(float) @ R.T) @ L
            out.append((aid[:8], lab, float(np.linalg.norm(delta)), float(np.linalg.norm(v - b))))
    return out


if __name__ == '__main__':
    rows = []
    for aid in sys.argv[1].split(','):
        rows += pairs(aid, sys.argv[2])
    if len(rows) < 3:
        print(json.dumps({'n': len(rows)}))
        raise SystemExit
    p = np.array([r[2] for r in rows])
    g = np.array([r[3] for r in rows])
    sp = np.corrcoef(np.argsort(np.argsort(p)), np.argsort(np.argsort(g)))[0, 1]
    pe = np.corrcoef(p, g)[0, 1]
    print(json.dumps({'n': len(rows), 'spearman': float(sp), 'pearson': float(pe),
                      'pred_range': [float(p.min()), float(p.max())],
                      'gap_range': [float(g.min()), float(g.max())]}, indent=1))