import struct, sys
from pathlib import Path
out = Path(sys.argv[1]) / 'output'
def f(p):
    b = p.read_bytes()
    return list(struct.unpack('<%df' % (len(b) // 4), b))
b, a = f(out / 'base.rt.before.f32'), f(out / 'ctrl.rt.after.f32')
print('norm', round(sum(x * x for x in b) ** 0.5, 4), 'delta_norm', round(sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5, 4))
lb, la = f(out / '00-base.logits'), f(out / '01-ctrl.logits')
print('margin base', round(lb[9542] - lb[874], 4), 'ctrl', round(la[9542] - la[874], 4))
print('router_dim', len(b), 'argmax', max(range(len(lb)), key=lb.__getitem__), max(range(len(la)), key=la.__getitem__))