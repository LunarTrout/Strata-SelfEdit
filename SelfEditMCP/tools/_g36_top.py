import numpy as np
u = np.loadtxt('trials/evolution/g36-direction.txt')
top = np.argsort(np.abs(u))[::-1][:8]
print('top comps', [(int(i), round(float(u[i]), 3)) for i in top])
print('norm', round(float(np.linalg.norm(u)), 4), 'len', len(u))