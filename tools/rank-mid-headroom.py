import glob, json
from collections import defaultdict

stats = defaultdict(lambda: [0, 0])
for rj in glob.glob('trials/*/result.json'):
    try:
        d = json.load(open(rj, encoding='utf-8-sig'))
    except Exception:
        continue
    if not ((d.get('summary') or {}).get('identity') or {}):
        continue
    for e in (d.get('baseline') or []) + (d.get('pairs') or []):
        if not isinstance(e, dict) or 'case' not in e:
            continue
        g = e.get('base_graders') or e.get('graders') or []
        if not g:
            continue
        stats[e['case']][0 if all(x.get('passed') for x in g) else 1] += 1

rows = [(c, p, f, p / (p + f)) for c, (p, f) in stats.items() if p + f >= 4 and 0.3 <= p / (p + f) <= 0.7]
rows.sort(key=lambda r: -r[1])
print('mid-headroom cases:', len(rows))
for c, p, f, r in rows[:15]:
    print('  %-34s pass=%d fail=%d rate=%.2f' % (c, p, f, r))