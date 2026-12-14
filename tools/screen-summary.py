import json, glob, re
from collections import defaultdict

rows = json.load(open('tools/screen-results.json', encoding='utf-8-sig'))
base = {r['case']: r for r in rows if r['layer'] == '-'}
cand = [r for r in rows if r.get('applied')]

# archive base verdicts per case
verd = defaultdict(list)
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or d.get('baseline') or []):
        if isinstance(e, dict):
            verd[e['case']].append(str(e.get('verdict', '?')).lower())

print('case | rank_before | archive verdicts | applied candidates: n_up/n')
for case, b in base.items():
    ups = [r for r in cand if r['case'] == case and (r.get('d_gold') or 0) > 0]
    downs = [r for r in cand if r['case'] == case and (r.get('d_gold') or 0) < 0]
    print(f"{case} | {b['rank_before']} | {verd.get(case, [])} | up {len(ups)} down {len(downs)}")