"""Find grounded runs with NONZERO swap/patch deltas at editable layers (real intervention effects)."""
import numpy as np, glob, os, re
EDIT = {3, 7, 11, 15, 19, 23, 27, 31, 35, 39}
hits = []
for r in glob.glob('trials/projection/*/output'):
    fs = os.listdir(r)
    for bf in [f for f in fs if f.endswith('.before.f32')]:
        m = re.match(r'(swap|patch|edit)_(\d+)\.L(\d+)\.before\.f32', bf)
        if not m:
            continue
        arm, src, dst = m.group(1), int(m.group(2)), int(m.group(3))
        if dst not in EDIT:
            continue
        af = f'{arm}_{src}.L{dst}.after.f32'
        if af not in fs:
            continue
        try:
            b = np.fromfile(os.path.join(r, bf), dtype=np.float32)
            a = np.fromfile(os.path.join(r, af), dtype=np.float32)
            dn = float(np.linalg.norm(a - b))
            if dn > 0.5:
                hits.append((dn, r.split(os.sep)[-2][:12], dst, arm))
        except Exception:
            pass
hits.sort(reverse=True)
print('nonzero intervention deltas at editable layers:', len(hits))
for dn, run, layer, arm in hits[:8]:
    print(round(dn, 2), run, 'L', layer, arm)