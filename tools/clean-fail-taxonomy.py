import json, glob, os, re
from collections import Counter


def classify(text):
    t = text.strip()
    if len(t) < 20:
        return 'empty_or_stub'
    low = t.lower()
    if 'cannot' in low and ('run' in low or 'shell' in low or 'exec' in low):
        return 'tool_unavailable'
    if re.search(r'\bfinal answer\b|\banswer:\b', low):
        return 'answered'
    if t.count('\n') > 40:
        return 'rambling'
    return 'other'


cnt = Counter()
examples = {}
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or d.get('baseline') or []):
        if not isinstance(e, dict):
            continue
        verdict = str(e.get('verdict', '?')).lower()
        if verdict not in ('loss', 'fail', 'both_failed'):
            continue
        for side in ('base', 'candidate'):
            L = e.get(side) or {}
            c = L.get('content') or ''
            if len(c) < 200:
                continue
            k = classify(c)
            cnt[(verdict, k)] += 1
            examples.setdefault((verdict, k), (os.path.basename(os.path.dirname(f))[:10], e.get('case')))

for k, v in sorted(cnt.items(), key=lambda x: -x[1]):
    print(k, v, examples[k])