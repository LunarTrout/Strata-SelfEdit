import json, glob, collections

v = collections.Counter()
for f in glob.glob('trials/*/result.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or d.get('baseline') or []):
        if isinstance(e, dict) and 'candidate' in e:
            v[str(e.get('verdict'))] += 1
print(v.most_common(8))