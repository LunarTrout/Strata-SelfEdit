"""Rank and delta structure of the 182-prefix capture ee26890e (L23, positions 545/540/535)."""
import sys
from pathlib import Path
import numpy as np
d = Path(sys.argv[1])
pos = ('L23p545', 'L23p540', 'L23p535')
X, D = [], []
for p in pos:
    xi = d / f'base.{p}.input.u16'
    b = np.fromfile(d / f'base.{p}.before.f32', dtype=np.float64)
    s = np.fromfile(d / f'sham.{p}.before.f32', dtype=np.float64)
    r = np.fromfile(d / f'rollback.{p}.before.f32', dtype=np.float64)
    X.append(np.fromfile(xi, dtype=np.uint16).view(np.float16).astype(np.float64))
    D.append(s - b)
    print(p, 'sham_delta', round(float(np.linalg.norm(s - b)), 5), 'rollback_delta', round(float(np.linalg.norm(r - b)), 5),
          'norm_base', round(float(np.linalg.norm(b)), 4))
X = np.stack(X)
U, S, Vt = np.linalg.svd(X - X.mean(0), full_matrices=False)
print('input_rows', X.shape, 'singular', [round(float(v), 4) for v in S])
Dm = np.stack(D)
print('delta_norms', [round(float(np.linalg.norm(v)), 5) for v in Dm], 'cos_pair_01',
      round(float((Dm[0] @ Dm[1]) / (np.linalg.norm(Dm[0]) * np.linalg.norm(Dm[1]) + 1e-12)), 4))