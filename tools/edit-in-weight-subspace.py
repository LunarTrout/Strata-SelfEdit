"""Measure how much of the steering direction lies in the dominant weight subspace."""
import json

import numpy as np

SLICE = 'trials/projection/7f7acc61f90cca528a50cb7a1f4379edf2ecbd0f3ced9e5acc0e660307a9808e.weights.f32'
POS = ['9824619f27dfbf18647dc55c', '27e37df58072c3d0c0d6913b']
NEG = ['a26fba80ddefb38b7c8f45aa', 'e0ca30f3231e21e1f7797683']

W = np.fromfile(SLICE, dtype=np.float32).reshape(256, 512).astype(np.float64)
u = np.mean([json.load(open('activations/%s.json' % i, encoding='utf-8-sig'))['mean'] for i in POS], axis=0) \
    - np.mean([json.load(open('activations/%s.json' % i, encoding='utf-8-sig'))['mean'] for i in NEG], axis=0)
u_sub = u[:256]

# dominant right singular directions of the measured slice (input space)
sv = np.linalg.svd(W, compute_uv=False)
print('slice singular values top5: ' + ' '.join('%.4f' % x for x in sv[:5]))
print('rms %.6f  |u|=%.4f  |u_sub|=%.4f cosine=%.4f' % (W.std(), np.linalg.norm(u), np.linalg.norm(u_sub),
                                                         float(u_sub @ W.mean(axis=1) / (np.linalg.norm(u_sub) * np.linalg.norm(W.mean(axis=1)) + 1e-12))))