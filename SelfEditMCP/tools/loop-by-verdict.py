import json, glob, os
from collections import Counter


def rep_ratio(text, n=8):
    if len(text) < n * 4:
        return 0.0
    grams = [text[i:i + n] for i in range(len(text) - n + 1)]
    c = Counter(grams)
    return c.most_common(1)[0][1] / len(grams)


buckets = Counter()
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    entries = d.get('pairs') or d.get('baseline') or []
    for e in entries:
        if not isinstance(e, dict):
            continue
        verdict = str(e.get('verdict', '?')).lower()
        for side in ('base', 'candidate'):
            L = e.get(side) or {}
            content = L.get('content') or ''
            if len(content) < 200:
                continue
            hi = rep_ratio(content) >= 0.10
            buckets[(verdict, 'loop' if hi else 'clean')] += 1

print('loop legs by verdict:')
for k, v in sorted(buckets.items()):
    print(k, v)