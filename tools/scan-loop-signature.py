import json, glob, os, re
from collections import Counter

def repetition_ratio(text, n=8):
    if len(text) < n * 4:
        return 0.0, 0
    grams = [text[i:i + n] for i in range(len(text) - n + 1)]
    c = Counter(grams)
    top, cnt = c.most_common(1)[0]
    return cnt / len(grams), cnt

rows = []
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    entries = d.get('pairs') or d.get('baseline') or []
    for e in entries:
        if not isinstance(e, dict):
            continue
        for side in ('base', 'candidate'):
            L = e.get(side) or {}
            content = L.get('content') or ''
            if len(content) < 200:
                continue
            r, cnt = repetition_ratio(content)
            rows.append((os.path.basename(os.path.dirname(f))[:12], e.get('case'), side, len(content), round(r, 3), cnt))

print('checked legs:', len(rows))
hi = [r for r in rows if r[4] >= 0.10]
print('legs with >=10% repeated 8-grams:', len(hi))
for r in sorted(hi, key=lambda x: -x[4])[:12]:
    print(r)
import statistics
print('median ratio=%.3f' % statistics.median([r[4] for r in rows]))