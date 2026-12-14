"""Steering direction placed in the lowest-energy input subspace of the measured weight slice."""
import json

import numpy as np

SLICE = 'trials/projection/7f7acc61f90cca528a50cb7a1f4379edf2ecbd0f3ced9e5acc0e660307a9808e.weights.f32'
POS = ['9824619f27dfbf18647dc55c', '27e37df58072c3d0c0d6913b']
NEG = ['a26fba80ddefb38b7c8f45aa', 'e0ca30f3231e21e1f7797683']
IN_DIM = 4096

W = np.fromfile(SLICE, dtype=np.float32).reshape(256, 512).astype(np.float64)
U, S, Vt = np.linalg.svd(W, full_matrices=False)
v_low = Vt[-1]  # least-energy input direction inside the slice
print('singular values low3: ' + ' '.join('%.4f' % x for x in S[-3:]))

u = np.mean([json.load(open('activations/%s.json' % i, encoding='utf-8-sig'))['mean'] for i in POS], axis=0) \
    - np.mean([json.load(open('activations/%s.json' % i, encoding='utf-8-sig'))['mean'] for i in NEG], axis=0)

rights = [0.0] * IN_DIM
rights[:len(v_low)] = v_low.tolist()
out = 'trials/evolution/low-energy-input-l23.proposal.json'
json.dump({'rank': 1, 'tensor': 'blk.23.attn_output.weight', 'lefts': [(u / np.linalg.norm(u)).tolist()],
           'rights': [rights], 'note': 'input factor = least-energy singular direction of measured slice'},
          open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', out, 'energy_of_chosen_direction=%.6f' % float(S[-1]))