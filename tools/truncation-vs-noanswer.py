import json, glob
from collections import Counter

cnt = Counter()
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or d.get('baseline') or []):
        if not isinstance(e, dict):
            continue
        verdict = str(e.get('verdict', '?')).lower()
        for side in ('base', 'candidate'):
            L = e.get(side) or {}
            if not isinstance(L, dict):
                continue
            wall = bool(L.get('budget_wall') or L.get('contract_budget_exhausted'))
            content = L.get('content') or ''
            truncated = wall or (len(content) > 0 and not content.rstrip().endswith(('.', ')', '"', '`')))
            cnt[(verdict, 'wall' if wall else ('cut' if truncated else 'clean'))] += 1

print(cnt.most_common())