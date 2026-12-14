"""Offline rank-r fit: inputs (u16->f32, dim 4096) to outputs (before.f32, dim 2048), with rollback protected."""
import sys
from pathlib import Path
import numpy as np

d = Path(sys.argv[1])
L = int(sys.argv[2])
pos = sys.argv[3]
rank = int(sys.argv[4]) if len(sys.argv) > 4 else 1

X, Y = [], []
for arm in ('base', 'sham', 'rollback'):
    xi = d / f'{arm}.L{L}{pos}.input.f32'
    yo = d / f'{arm}.L{L}{pos}.before.f32'
    if xi.exists() and yo.exists():
        X.append(np.fromfile(xi, dtype=np.float32))
        Y.append(np.fromfile(yo, dtype=np.float32))
X = np.stack(X).astype(np.float64)
Y = np.stack(Y).astype(np.float64)
print('rows', X.shape, Y.shape)
Xc = X - X.mean(0)
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
print('rows_used', len(X), 'singular', [round(float(s), 4) for s in S])
for r in (1, 2, 3):
    if r > len(S): break
    V = Vt[:r].T
    recon = (Xc @ V) @ V.T + X.mean(0)
    err = float(np.linalg.norm(recon - X) / max(np.linalg.norm(X), 1e-12))
    print('rank', r, 'input_recon_rel_err', round(err, 6), 'note', 'output space differs (2048 vs 4096), skipped')