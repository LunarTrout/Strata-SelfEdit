import struct, sys
from pathlib import Path
out = Path(sys.argv[1]) / 'output'
def f(n):
    b = (out / n).read_bytes()
    return list(struct.unpack('<%df' % (len(b) // 4), b))
base, don = f('base.site.before.f32'), f('don.site.donor')
d = [x - y for x, y in zip(don, base)]
print('norm_base', round(sum(x * x for x in base) ** 0.5, 4),
      'norm_shift', round(sum(x * x for x in d) ** 0.5, 4),
      'ratio', round(sum(x * x for x in d) ** 0.5 / sum(x * x for x in base) ** 0.5, 5))