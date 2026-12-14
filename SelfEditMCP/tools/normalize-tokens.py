import sys
from pathlib import Path

src = Path(sys.argv[1])
dst = Path(sys.argv[2])
ids = [t for t in src.read_text(encoding='utf-8').split() if t.strip().lstrip('-').isdigit()]
dst.write_text(','.join(ids), encoding='utf-8')
print('tokens', len(ids), '->', dst)