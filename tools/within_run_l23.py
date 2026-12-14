"""Within-run effect of the L31 adapter measured at L23 output (base -> patch -> base)."""
import struct, sys
from pathlib import Path
d = Path(sys.argv[1]) / 'output'
def f32(p):
    b = p.read_bytes()
    return list(struct.unpack('<%df' % (len(b) // 4), b))
before, after = f32(d / '00-base.before.f32'), f32(d / '01-patch.after.f32')
n_before = sum(x * x for x in before) ** 0.5
delta = [a - b for a, b in zip(after, before)]
n_delta = sum(x * x for x in delta) ** 0.5
lg = {k: f32(d / f'{k}.logits') for k in ('00-base', '01-patch')}
print('norm_before', round(n_before, 4), 'norm_delta', round(n_delta, 4), 'ratio', round(n_delta / n_before, 5))
for pair in ((9542, 874),):
    for k, v in lg.items():
        print(k, 'margin', round(v[pair[0]] - v[pair[1]], 4), 'top_argmax', max(range(len(v)), key=v.__getitem__))