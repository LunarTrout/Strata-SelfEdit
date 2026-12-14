import json, glob
from pathlib import Path
rows = []
for f in glob.glob('adapters/*.json'):
    d = json.loads(open(f, encoding='utf-8-sig').read())
    c = d.get('components') or []
    if len(c) == 1 and c[0].get('kind') == 'gdn':
        rows.append((Path(f).stem, c[0].get('layer'), d.get('hypothesis', '')[:60]))
print('count', len(rows))
for r in sorted(rows)[:6]:
    print(r)