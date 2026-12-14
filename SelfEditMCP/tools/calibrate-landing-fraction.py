"""How much of a site intervention actually lands in the residual row, per layer."""
import os
import sys

import numpy as np

run_dir = sys.argv[1]
out = os.path.join(run_dir, 'output')


def load(name):
    p = os.path.join(out, name)
    if not os.path.exists(p):
        return None
    return np.fromfile(p, dtype='<f4').astype(np.float64)


for arm, layer in (('swap_27', 'L27'), ('swap_31', 'L31'), ('swap_35', 'L35'), ('swap_39', 'L39')):
    after = load('%s.%s.after.f32' % (arm, layer))
    before = load('%s.%s.before.f32' % (arm, layer))
    base = load('base.%s.before.f32' % layer)
    if after is None or before is None or base is None:
        print(arm, layer, 'missing artifacts')
        continue
    ind = float(np.linalg.norm(after - before))
    dist = float(np.linalg.norm(base - before))
    print('%-8s %-4s induced_l2=%9.4f  |row|=%7.4f  induced/dist=%.4f  cos=%.4f'
          % (arm, layer, ind, np.linalg.norm(before), ind / dist if dist else float('nan'),
             float(np.dot(after - before, base - before) / (np.linalg.norm(after - before) * dist))))