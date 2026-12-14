"""Landing calibration for any diagnostic plan (reads arms/targets from plan.json)."""
import json
import os
import sys

import numpy as np

run_dir = sys.argv[1]
out = os.path.join(run_dir, 'output')
plan = json.load(open(os.path.join(run_dir, 'plan.json'), encoding='utf-8-sig'))
targets = plan.get('targets', {})


def load(name):
    p = os.path.join(out, name)
    return np.fromfile(p, dtype='<f4').astype(np.float64) if os.path.exists(p) else None


for arm, sites in plan.get('arms', {}).items():
    for tgt in sites:
        layer = targets[tgt]['layer']
        after = load('%s.%s.after.f32' % (arm, tgt))
        before = load('%s.%s.before.f32' % (arm, tgt))
        base = load('base.%s.before.f32' % tgt)
        if after is None or before is None or base is None:
            print('%-10s %-4s pending' % (arm, tgt))
            continue
        ind = float(np.linalg.norm(after - before))
        dist = float(np.linalg.norm(base - before))
        cos = float(np.dot(after - before, base - before) / (np.linalg.norm(after - before) * dist)) if dist else float('nan')
        print('%-10s %-4s induced_l2=%9.4f |row|=%7.4f ratio=%.4f cos=%.4f' % (arm, tgt, ind, np.linalg.norm(before), ind / dist if dist else float('nan'), cos))