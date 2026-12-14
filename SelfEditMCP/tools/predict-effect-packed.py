"""Pre-run effect prediction from PACKED factors (digest-verified), fixing the scale loss in predict-effect-cpu.py."""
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
    a = np.frombuffer(raw, '<f4').reshape(c['rank'], c[dim]).astype(float)
    if not np.isfinite(a).all():
        raise ValueError('nonfinite factor')
    return a


def main(aid, tids):
    leader = e.g.load(ROOT / 'leader.json')
    a = e.g.load(ROOT / 'adapters' / (aid + '.json'))
    rows, meas = [], []
    for c in a['components']:
        L = factor(c, 'left', 'output_dim')
        R = factor(c, 'right', 'input_dim')
        label = 'L%d' % c['layer']
        scale = float(c.get('scale', 1.0))
        for d in e.get_bank(tids, leader):
            x, b = e.snapshot(d, 'source', label)
            delta = scale * ((x.astype(float) @ R.T) @ L)
            row = dict(trial=d['trial_id'], layer=c['layer'], pred_shift=float(np.linalg.norm(delta)))
            if label in d['branches'].get('donor', {}).get('files', {}):
                _, v = e.snapshot(d, 'donor', label)
                y = v.astype(float) - b.astype(float)
                row['measured_gap'] = float(np.linalg.norm(y))
                nd, ny = np.linalg.norm(delta), np.linalg.norm(y)
                row['align'] = float(delta @ y / (nd * ny)) if nd and ny else None
                meas.append(row['measured_gap'])
            rows.append(row)
    norm = float(np.sqrt(((sum((float(c.get('scale', 1.0)) * factor(c, 'left', 'output_dim')) ** 2 for c in a['components'])) *
                          (sum((float(c.get('scale', 1.0)) * factor(c, 'right', 'input_dim')) ** 2 for c in a['components']))).sum())) if False else None
    out = dict(adapter=aid, rank=a['components'][0]['rank'],
               mean_pred_shift=float(np.mean([r['pred_shift'] for r in rows])) if rows else None,
               n_rows=len(rows), n_measured=len(meas),
               mean_measured_gap=float(np.mean(meas)) if meas else None,
               ratio=sum(r['pred_shift'] for r in rows if 'measured_gap' in r) /
                     sum(r['measured_gap'] for r in rows if 'measured_gap' in r)
                     if any('measured_gap' in r for r in rows) else None,
               rows=rows)
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2].split(','))