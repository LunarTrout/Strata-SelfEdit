"""Build multi-layer grounded adapter: stack L23+L31+L35 before-deltas from 3b64d240d452."""
import numpy as np, glob, json
d = glob.glob('trials/projection/3b64d240d452*/output')[0]
layers = [23, 31, 35]
sums = {}
for L in layers:
    b = np.fromfile(f'{d}/base.L{L}.before.f32', dtype=np.float32)
    s = np.fromfile(f'{d}/swap_{L}.L{L}.before.f32', dtype=np.float32)
    dn = float(np.linalg.norm(s - b))
    sums[L] = (s - b) / dn if dn > 0.5 else None
    print('L', L, 'delta norm', round(dn, 3))
# stack normalized deltas per layer (each layer separate adapter component)
out = {}
for L, u in sums.items():
    if u is None:
        continue
    out[L] = [[i, round(float(u[i]), 6)] for i in range(len(u))]
json.dump(out, open('trials/evolution/multilayer-grounded.json', 'w'))
print('layers stacked:', list(out.keys()))