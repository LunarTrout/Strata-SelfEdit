"""Does the sign of alpha predict confirmed paired outcomes? (non-guess rule if it holds)"""
import json, glob
from collections import defaultdict

buckets = defaultdict(lambda: defaultdict(int))
details = []
for f in sorted(glob.glob('adapters/*.json')):
    try:
        a = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    alpha = a.get('alpha')
    if alpha is None:
        continue
    tid = f.split('\\')[-1].split('/')[-1].replace('.json', '')[:24]
    sign = 'negative' if alpha < 0 else ('zero' if alpha == 0 else 'positive')
    band = f"|a|={abs(alpha)}"
    for rf in sorted(glob.glob('trials/*/result.json')):
        try:
            d = json.load(open(rf, encoding='utf-8'))
        except Exception:
            continue
        if (d.get('adapter_id') or (d.get('summary') or {}).get('adapter')) != tid:
            continue
        for e in (d.get('pairs') or []):
            if not isinstance(e, dict):
                continue
            v = str(e.get('verdict', '?')).lower()
            buckets[sign][v] += 1
            if v in ('win', 'loss'):
                details.append((tid[:8], alpha, band, e.get('case'), v))

print({k: dict(v) for k, v in buckets.items()})
print('informative legs:', len(details))
for row in sorted(details, key=lambda r: -abs(r[1]))[:12]:
    print(row)