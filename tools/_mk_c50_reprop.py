import json, numpy as np
d = json.load(open('adapters/c50c90fe0413875d88f3e874.json'))
u = np.array([x[1] for x in d['unit_direction']])
L = [u.tolist()]
R = [np.pad(u, (0, 4096 - len(u))).tolist()]
q = {'kind': 'fit', 'rank': 1, 'lefts': L, 'rights': R,
     'tensor': 'blk.23.attn_output.weight', 'input_format': 'f32',
     'magnitude': 1.0, 'gain': 1.0, 'target_shift': 0.1, 'pair_count': 1}
json.dump(q, open('trials/evolution/c50-rank4-reprop.json', 'w'))
print('written c50 reprop, rank', q['rank'], 'left len', len(L[0]), 'right len', len(R[0]))