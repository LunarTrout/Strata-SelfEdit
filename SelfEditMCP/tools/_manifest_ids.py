import json
from pathlib import Path
for m in ('bbeh_baseline', 'bbeh-leader-vs-bare'):
    root = Path(__file__).resolve().parents[1]
    p = root / 'trials' / 'manifests' / f'{m}.json'
    d = json.loads(p.read_bytes().decode('utf-8', 'replace'))
    ids = [c['id'] for g in d['groups'] for c in g['cases']]
    print(m, d.get('promotion'), ids)