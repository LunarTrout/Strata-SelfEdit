"""Compare fast-loop bench_measure runs per case: base vs candidate answers."""
import glob
import json

rows = {}
for path in sorted(glob.glob('trials/harness/*.json')):
    d = json.load(open(path, encoding='utf-8-sig'))
    tag = path.split('\\')[-1]
    items = d if isinstance(d, list) else d.get('rows', [])
    for r in items:
        if not isinstance(r, dict) or 'id' not in r:
            continue
        key = (r['id'], r.get('applied') or 'base')
        rows.setdefault(key, []).append((tag, r.get('got'), r.get('ok'), r.get('truncated'), r.get('tokens')))

for key in sorted(rows):
    print('%-22s %-24s %s' % (key[0], key[1][:24], rows[key][-1]))