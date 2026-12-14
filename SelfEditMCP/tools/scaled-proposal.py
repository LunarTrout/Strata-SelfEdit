"""Write a scaled copy of an existing factored proposal (dose change without re-fitting)."""
import json, sys
from pathlib import Path

src, dst, scale = sys.argv[1], sys.argv[2], float(sys.argv[3])
p = json.loads(Path(src).read_text(encoding='utf-8-sig'))
lefts = p.get('lefts') or [p['left']]
rights = p.get('rights') or [p['right']]
out = {'rank': p.get('rank', 1), 'tensor': p.get('tensor'),
       'lefts': [[v * scale for v in row] for row in lefts],
       'rights': [[v * scale for v in row] for row in rights]}
Path(dst).write_text(json.dumps(out), encoding='utf-8')
import math
norm = math.sqrt(sum(v * v for row in out['lefts'] for v in row)) * math.sqrt(sum(v * v for row in out['rights'] for v in row))
print('wrote', dst, 'scale', scale, 'approx_product_norm', round(norm, 4))