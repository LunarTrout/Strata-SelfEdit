"""How far apart are captured projection rows across arms/layers? Real-state magnitude check."""
import glob, os, sys

import numpy as np

run_dir = sys.argv[1]
out = os.path.join(run_dir, 'output')
rows = {}
for f in sorted(glob.glob(os.path.join(out, '*.before.f32'))):
    name = os.path.basename(f)[:-len('.before.f32')]
    rows[name] = np.fromfile(f, dtype='<f4').astype(np.float64)
names = sorted(rows)
print('rows:', len(names), 'dim:', rows[names[0]].size if names else None)
pairs = []
for i, a in enumerate(names):
    for b in names[i + 1:]:
        d = rows[a] - rows[b]
        pairs.append((a, b, float(np.linalg.norm(d)), float(np.linalg.norm(rows[a]))))
pairs.sort(key=lambda p: -p[2])
for a, b, dn, na in pairs[:10]:
    print('  %-18s vs %-18s l2=%9.3f  |row|=%.3f' % (a, b, dn, na))