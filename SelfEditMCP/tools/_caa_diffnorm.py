import json, numpy as np
pos = json.load(open('activations/27e37df58072c3d0c0d6913b.json'))['mean']
neg = json.load(open('activations/a26fba80ddefb38b7c8f45aa.json'))['mean']
p = np.array(pos); n = np.array(neg)
diff = p - n
print('diff_norm', round(float(np.linalg.norm(diff)), 4))
u = diff / np.linalg.norm(diff)
print('cos(pos,neg)', round(float(p @ n / (np.linalg.norm(p) * np.linalg.norm(n))), 4))
# also within-sorting pair
pos2 = np.array(json.load(open('activations/510fac7ba8819dce569b8591.json'))['mean'])
neg2 = np.array(json.load(open('activations/8951e7ae85a48e30b05e450d.json'))['mean'])
print('within-sorting diff_norm', round(float(np.linalg.norm(pos2 - neg2)), 4))