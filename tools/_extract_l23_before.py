import numpy as np, glob, json
d = glob.glob('trials/projection/3b64d240d452*/output')[0]
for L in (23, 31, 35):
    b = np.fromfile(f'{d}/base.L{L}.before.f32', dtype=np.float32)
    s = np.fromfile(f'{d}/swap_{L}.L{L}.before.f32', dtype=np.float32)
    dn = float(np.linalg.norm(s - b))
    print('L', L, 'before-delta norm', round(dn, 3))
    if L == 23 and dn > 0.5:
        u = (s - b) / dn
        pairs = [[i, round(float(u[i]), 6)] for i in range(len(u))]
        json.dump(pairs, open('trials/evolution/l23-before-pairs.json', 'w'))
        print('saved l23 before-pairs', len(pairs))