import json, sys
from pathlib import Path
d = Path(sys.argv[1])
for p in sorted(d.glob('*.base.json')) + sorted(d.glob('*.candidate.json')):
    j = json.loads(p.read_text(encoding='utf-8-sig'))
    txt = j.get('text') or j.get('content') or ''
    print(p.name, 'keys', list(j.keys())[:8], 'len', len(txt), 'tail', repr(txt[-70:]))