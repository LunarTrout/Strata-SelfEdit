"""Leave-one-case validation: fit a rank-1 map on two cases, predict the held-out response direction."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import evolution as e
import numpy as np


def main(layer_idx, tids):
    leader = e.g.load(ROOT / 'leader.json')
    bank = e.get_bank(tids.split(','), leader)
    lab = 'L%d' % layer_idx
    rows = []
    for d in bank:
        br = d['branches']
        if lab not in br.get('source', {}).get('files', {}) or lab not in br.get('donor', {}).get('files', {}):
            continue
        x, b = e.snapshot(d, 'source', lab)
        _, v = e.snapshot(d, 'donor', lab)
        rows.append((d['trial_id'][:8], np.asarray(x, dtype=float), np.asarray(v - b, dtype=float)))
    if len(rows) < 3:
        print(json.dumps({'n_rows': len(rows)}))
        return
    out = []
    for i in range(len(rows)):
        tr = [r for j, r in enumerate(rows) if j != i]
        X = np.stack([r[1] for r in tr])
        Y = np.stack([r[2] for r in tr])
        # Exact low-rank SVD via orthonormal bases for the two sample spans.
        qx,rx=np.linalg.qr(X.T,mode="reduced")
        qy,ry=np.linalg.qr(Y.T,mode="reduced")
        u,s,vt=np.linalg.svd(rx @ ry.T,full_matrices=False)
        x_te,y_te=rows[i][1],rows[i][2]
        pred = ((x_te @ qx) @ u[:,0]) * s[0] * (vt[0] @ qy.T)
        nd, ny = np.linalg.norm(pred), np.linalg.norm(y_te)
        out.append(dict(held_out=rows[i][0], train_cases=len(tr),
                        cos=float(pred @ y_te / (nd * ny)) if nd and ny else None,
                        pred_l2=float(nd), gap_l2=float(ny),
                        ratio=float(nd / ny) if ny else None))
    print(json.dumps({'layer': layer_idx, 'results': out,
                      'mean_cos': float(np.mean([r['cos'] for r in out]))}, indent=1, allow_nan=False))


if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2])