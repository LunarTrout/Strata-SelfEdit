"""Scan grounded projection runs for nonzero deltas at EDITABLE layers (3,7,11,15,19,23,27,31,35,39)."""
import numpy as np, glob, os, re
EDIT = {3, 7, 11, 15, 19, 23, 27, 31, 35, 39}
hits = []
for r in glob.glob('trials/projection/*/output'):
    fs = os.listdir(r)
    befores = [f for f in fs if f.endswith('.before.f32')]
    afters = [f for f in fs if f.endswith('.after.f32')]
    for bf in befores:
        m = re.match(r'.*\.L(\d+)\.', bf)
        if not m:
            continue
        layer = int(m.group(1))
        if layer not in EDIT:
            continue
        arm = bf.split('.')[0]
        af = [f for f in afters if f.startswith(arm + '.') and f'.L{layer}.' in f]
        if not af:
            continue
        try:
            b = np.fromfile(os.path.join(r, bf), dtype=np.float32)
            a = np.fromfile(os.path.join(r, af[0]), dtype=np.float32)
            dn = float(np.linalg.norm(a - b))
            if dn > 0.5:
                hits.append((dn, r.split(os.sep)[-2][:12], layer, af[0]))
        except Exception:
            pass
hits.sort(reverse=True)
print('editable-layer nonzero deltas:', len(hits))
for dn, run, layer, f in hits[:8]:
    print(round(dn, 2), run, 'L', layer, f)