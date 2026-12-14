"""Scan grounded projection runs for nonzero base-vs-patch/ctrl deltas (usable for factored adapters)."""
import numpy as np, glob, os
runs = glob.glob('trials/projection/*/output')
hits = []
for r in runs:
    fs = os.listdir(r)
    base = [f for f in fs if f.endswith('.before.f32') and 'base' in f]
    other = [f for f in fs if f.endswith('.after.f32')]
    if not base or not other:
        continue
    try:
        b = np.fromfile(os.path.join(r, base[0]), dtype=np.float32)
        for o in other[:2]:
            a = np.fromfile(os.path.join(r, o), dtype=np.float32)
            dn = float(np.linalg.norm(a - b))
            if dn > 0.5:
                hits.append((dn, r.split(os.sep)[-2][:12], o))
    except Exception:
        pass
hits.sort(reverse=True)
print('runs with nonzero delta (>0.5):', len(hits))
for dn, run, o in hits[:8]:
    print(round(dn, 3), run, o)