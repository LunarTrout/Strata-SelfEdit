"""Gate an edit against drift measured on several legs, not one leg."""
import glob
import os
import sys

import numpy as np


def legs(run_dir):
    out = os.path.join(run_dir, 'output')
    L = {}
    for f in sorted(glob.glob(os.path.join(out, '*.logits'))):
        L[os.path.basename(f)[:-len('.logits')]] = np.fromfile(f, dtype='<f4')
    base = [k for k in L if k.startswith('00-base')]
    rb = [k for k in L if 'rollback' in k]
    arm = [k for k in L if k not in base and k not in rb]
    if not base or not rb or not arm:
        return None
    drift = float(np.linalg.norm(L[rb[0]] - L[base[0]]))
    eff = float(np.linalg.norm(L[arm[0]] - L[base[0]]))
    return eff / drift


ratios = []
for run_dir in sys.argv[1:]:
    r = legs(run_dir)
    print(os.path.basename(run_dir), 'ratio=%s' % ('n/a' if r is None else round(r, 4)))
    if r is not None:
        ratios.append(r)
if len(ratios) >= 2:
    m = float(np.median(ratios))
    sd = float(np.std(ratios))
    print('median=%.4f sd=%.4f n=%d gate_pass=%s' % (m, sd, len(ratios), m - sd > 1.0))