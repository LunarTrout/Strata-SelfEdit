"""Same-run noise floor from the 40-layer scan: base vs sham vs rollback logits in ONE run."""
import struct, sys
from pathlib import Path


def f32(p):
    b = p.read_bytes()
    return list(struct.unpack('<%df' % (len(b) // 4), b))


out = Path(sys.argv[1]) / 'output'
pair = [int(x) for x in sys.argv[2:4]]
res = {}
for tag in ('00-base', '01-sham', '02-rollback'):
    p = out / f'{tag}.logits'
    if p.exists():
        lg = f32(p)
        res[tag] = (round(lg[pair[0]] - lg[pair[1]], 4), max(range(len(lg)), key=lg.__getitem__))
base = res.get('00-base')
print('base', base)
for k, v in res.items():
    if k != '00-base' and base:
        print(k, v, 'delta_margin', round(v[0] - base[0], 4), 'argmax_same', v[1] == base[1])