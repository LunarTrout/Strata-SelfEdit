"""Per-layer state norms from one scan run: picks sites with leverage, not noise."""
import struct, sys
from pathlib import Path
out = Path(sys.argv[1]) / 'output'
editable = {3, 7, 11, 15, 19, 23, 27, 31, 35, 39}
rows = []
for p in sorted(out.glob('base.L*.before.f32')):
    layer = int(p.name.split('.')[1][1:])
    b = p.read_bytes()
    v = struct.unpack('<%df' % (len(b) // 4), b)
    rows.append((layer, round(sum(x * x for x in v) ** 0.5, 4)))
for layer, n in sorted(rows):
    print(layer, n, 'EDITABLE' if layer in editable else '')