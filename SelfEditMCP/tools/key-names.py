import json, glob, collections

c = collections.Counter()
for f in glob.glob('trials/*/result.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or d.get('baseline') or []):
        if isinstance(e, dict):
            c[tuple(sorted(k for k in ('base', 'candidate', 'cand') if k in e))] += 1
print(c.most_common(6))