import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import evolution as e

bank = e.get_bank(['2f416d92647512600f5627fc', '9f82bc6462b1e604278c1570'], e.g.load(Path('leader.json')))
rec = bank[0]
print('rec keys', sorted(rec.keys()))
br = rec['branches']
print('roles', list(br.keys()))
print('one branch keys', {k: (type(v).__name__) for k, v in br['source'].items()})
files = br['source']['files']
print('file tags', sorted(files.keys())[:8], '...n=', len(files))
for tag in ('L23', 'L27'):
    if tag in files:
        s = e.snapshot(rec, 'source', tag)
        print(tag, 'snapshot type', type(s).__name__, 'len', len(s) if hasattr(s, '__len__') else None,
              [getattr(x, 'shape', None) for x in s] if isinstance(s, (list, tuple)) else str(s)[:80])