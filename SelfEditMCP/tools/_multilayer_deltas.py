import numpy as np, glob
d = glob.glob('trials/projection/db7087287dd5*/output')[0]
for L in (27, 31, 35, 39):
    b = np.fromfile(f'{d}/base.L{L}.before.f32', dtype=np.float32)
    a = np.fromfile(f'{d}/swap_{L}.L{L}.after.f32', dtype=np.float32)
    print('L', L, 'delta norm', round(float(np.linalg.norm(a - b)), 3))