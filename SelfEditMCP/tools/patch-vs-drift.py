"""Compare a patch arm against the measured run-to-run drift of a diagnostic run."""
import glob, json, os, sys

import numpy as np

run_dir = sys.argv[1]
out = os.path.join(run_dir, 'output')
logits = {}
for f in sorted(glob.glob(os.path.join(out, '*.logits'))):
    name = os.path.basename(f)[:-len('.logits')]
    logits[name] = np.fromfile(f, dtype='<f4')
base = logits.get('00-base')
if base is None:
    print('no base logits'); raise SystemExit(1)
rows = []
for name, arr in logits.items():
    if name == '00-base' or arr.shape != base.shape:
        continue
    d = arr - base
    rows.append((name, float(np.abs(d).max()), float(np.linalg.norm(d)), len(arr)))
rollback = [r for r in rows if 'rollback' in r[0]]
if not rollback:
    print('no rollback leg: drift unknown; ratios not computed')
    raise SystemExit(2)
drift = rollback[0][1]
print('vocab', base.size, 'measured drift (max|d|) = %.4f' % drift)
for name, mx, l2, n in sorted(rows, key=lambda r: -r[1]):
    print('  %-22s max|d|=%.4f l2=%.4f ratio=%.2f' % (name, mx, l2, mx / drift if drift else float('nan')))