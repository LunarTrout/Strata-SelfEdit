"""Do repeated fast screens of one adapter agree case by case? Noise floor of the quick loop."""
import glob, json, sys
from collections import defaultdict

adapter = sys.argv[1]
per_case = defaultdict(list)
for f in glob.glob('trials/jobs/*.json'):
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    res = d.get('result') or {}
    if res.get('adapter_id') != adapter:
        continue
    for row in res.get('rows') or []:
        per_case[row['case']].append((row['verdict'], row.get('base_tokens'), row.get('candidate_tokens')))

print('cases:', len(per_case))
flips = stable = 0
for case, runs in sorted(per_case.items()):
    verdicts = {v for v, _, _ in runs}
    tag = 'STABLE' if len(verdicts) == 1 else 'FLIP'
    flips += tag == 'FLIP'
    stable += tag == 'STABLE'
    print('  %-24s %s %s' % (case, tag, [(v, b, c) for v, b, c in runs]))
print('stable=%d flip=%d' % (stable, flips))