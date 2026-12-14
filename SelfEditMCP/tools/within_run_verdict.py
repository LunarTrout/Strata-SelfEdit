"""Verdict rule for within-run causal probes: edit arm must exceed the control spread."""
import sys
from pathlib import Path
import numpy as np

d = Path(sys.argv[1])
site = sys.argv[2]
edit = sys.argv[3]
controls = ('sham', 'rollback')
base = np.fromfile(d / f'base.{site}.before.f32', dtype=np.float32)
vals = {}
for arm in (edit,) + controls:
    p = d / f'{arm}.{site}.before.f32'
    if p.exists():
        vals[arm] = float(np.linalg.norm(np.fromfile(p, dtype=np.float32) - base))
if edit not in vals:
    print('edit arm missing'); raise SystemExit(1)
ctrl_max = max(vals[c] for c in controls if c in vals)
print('deltas', {k: round(v, 5) for k, v in vals.items()})
print('base_norm', round(float(np.linalg.norm(base)), 4), 'control_max', round(ctrl_max, 5),
      'ratio', round(vals[edit] / (ctrl_max + 1e-12), 3),
      'verdict', 'SEPARATED' if vals[edit] > 2 * ctrl_max else 'not_separated')
