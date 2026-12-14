import json, glob, os, collections

cells = collections.Counter()
both_failed = []
for f in sorted(glob.glob('trials/*/result.json')):
    tid = os.path.basename(os.path.dirname(f))
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or []):
        if not isinstance(e, dict) or 'candidate' not in e:
            continue
        v = str(e.get('verdict', '')).lower()
        cells[v] += 1
        if v == 'both_failed':
            both_failed.append((tid, e.get('case')))

print('cells:', cells.most_common())
print('both_failed total:', len(both_failed))
seen = collections.Counter(c for _, c in both_failed)
for c, n in seen.most_common(15):
    print(n, c)
print('trials with both_failed:', len({t for t, _ in both_failed}))