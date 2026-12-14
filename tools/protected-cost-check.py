"""Counterexample test: does source-only ranking hide a larger protected-row cost?"""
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


def rows(aid, tids):
    leader = e.g.load(ROOT / 'leader.json')
    a = e.g.load(ROOT / 'adapters' / (aid + '.json'))
    out = []
    for c in a['components']:
        L, R = factor(c, 'left', 'output_dim'), factor(c, 'right', 'input_dim')
        lab = 'L%d' % c['layer']
        for d in e.get_bank(tids.split(','), leader):
            br = d['branches']
            need = {k for k in ('source', 'protected') if k in br}
            if any(lab not in br[k].get('files', {}) for k in need):
                continue
            xs, _ = e.snapshot(d, 'source', lab)
            rec = dict(adapter=aid, layer=c['layer'], trial=d['trial_id'][:8])
            for k in ('source', 'protected'):
                if lab in br.get(k, {}).get('files', {}):
                    x, _ = e.snapshot(d, k, lab)
                    delta = (x.astype(float) @ R.T) @ L
                    rec[k] = float(np.linalg.norm(delta))
            if 'source' in rec and 'protected' in rec:
                rec['ratio'] = rec['protected'] / rec['source'] if rec['source'] else None
            out.append(rec)
    return out


if __name__ == '__main__':
    data = []
    for aid in sys.argv[1].split(','):
        data += rows(aid, sys.argv[2])
    flagged = [r for r in data if r.get('ratio') is not None and r['ratio'] > 1.0]
    print(json.dumps({'n': len(data), 'protected_gt_source': len(flagged),
                      'max_ratio': max([r['ratio'] for r in data if r.get('ratio') is not None], default=None),
                      'rows': data}, indent=1, allow_nan=False))