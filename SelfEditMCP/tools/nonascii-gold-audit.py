import json, glob, re
from collections import Counter

nonascii_cases = []
for f in sorted(glob.glob('bench/*.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('target') is not None:
            t = str(c['target'])
            if any(ord(ch) > 127 for ch in t):
                nonascii_cases.append((c['id'], t[:40]))

print('cases with non-ascii gold:', len(nonascii_cases))
for cid, t in nonascii_cases[:12]:
    print(cid, repr(t))

cnt = Counter()
ids = {cid for cid, _ in nonascii_cases}
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or d.get('baseline') or []):
        if isinstance(e, dict) and e.get('case') in ids:
            cnt[str(e.get('verdict', '?')).lower()] += 1
print('legs on those cases by verdict:', cnt.most_common())