"""Replay a rank-r proposal on held-out arm outputs and compare with the measured arm delta."""
import json, sys
from pathlib import Path
import numpy as np
prop = json.loads(Path(sys.argv[1]).read_text())
L = np.array(prop['lefts'], dtype=np.float64)
R = np.array(prop['rights'], dtype=np.float64)
d = Path(sys.argv[2])
site = sys.argv[3]
x = np.fromfile(d / f'{site}.before.f32', dtype=np.float32).astype(np.float64)
y = np.fromfile(d / f'{site}.after.f32', dtype=np.float32).astype(np.float64)
actual = y - x
pred = np.zeros_like(x)
for l, r in zip(L, R):
    rv = r.astype(np.float64)
    pred += float(rv @ x) * rv
print('rank', prop['rank'], 'norm_actual', round(float(np.linalg.norm(actual)), 4),
      'norm_pred', round(float(np.linalg.norm(pred)), 4),
      'cos', round(float((actual @ pred) / (np.linalg.norm(actual) * np.linalg.norm(pred) + 1e-12)), 4),
      'rel_err', round(float(np.linalg.norm(pred - actual) / (np.linalg.norm(actual) + 1e-12)), 4))