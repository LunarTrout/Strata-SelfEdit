import numpy as np, json
u = np.loadtxt('trials/evolution/l39-swap-direction.txt')
# existing adapter elem0=[0, -0.0019] => pairs are (index, coefficient)? or (a,b) vector components?
# elem_type list, len 2048, output_dim 2048 => each elem is a 2-vector? That would be 4096 dims. More likely (idx, val).
pairs = [[i, round(float(u[i]), 6)] for i in range(len(u))]
json.dump(pairs, open('trials/evolution/l39-pairs-idx.json', 'w'))
print('pairs', len(pairs), 'sample', pairs[:2])