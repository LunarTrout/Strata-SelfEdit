import numpy as np, sys, glob
d = glob.glob('trials/projection/db7087287dd5*/output')[0]
for L in (35, 39):
    b = np.fromfile(f'{d}/base.L{L}.before.f32', dtype=np.float32)
    s = np.fromfile(f'{d}/swap_{L}.L{L}.before.f32', dtype=np.float32)
    a = np.fromfile(f'{d}/swap_{L}.L{L}.after.f32', dtype=np.float32)
    print('L', L, 'after-before', round(float(np.linalg.norm(a - b)), 3),
          'swapbefore-basebefore', round(float(np.linalg.norm(s - b)), 3))