"""Per-site repeat noise: l2 distance between two selfedit-off legs at the same position."""
import glob
import json
import os

import numpy as np

run = 'trials/projection/bcccc240c5db454baff598be9681f7b6/output'
files = sorted(glob.glob(os.path.join(run, '*.f32')))
pairs = {}
for f in files:
    name = os.path.basename(f)
    if '.before.' in name and name.startswith(('base.', 'sham.', 'rollback.')):
        leg = name.split('.')[0]
        site = name.split('.')[1]
        pairs.setdefault(site, {})[leg] = f
rows = []
for site, legs in sorted(pairs.items()):
    if 'sham' not in legs or 'rollback' not in legs:
        continue
    a = np.fromfile(legs['sham'], dtype=np.float32)
    b = np.fromfile(legs['rollback'], dtype=np.float32)
    d = float(np.linalg.norm(a - b))
    rows.append((site, d, a.size))
rows.sort(key=lambda r: int(site_num(r[0])) if False else 0)
rows = sorted(rows, key=lambda r: r[1])
print('sites compared:', len(rows))
for site, d, n in rows[:8]:
    print('%-4s noise_l2=%.4f dim=%d' % (site, d, n))
if rows:
    vals = [r[1] for r in rows]
    print('median=%.4f max=%.4f' % (sorted(vals)[len(vals) // 2], max(vals)))