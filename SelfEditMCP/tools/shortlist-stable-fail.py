"""Write a screening shortlist of base-deterministic-fail cases from job history."""
import glob
import json
from collections import defaultdict

per = defaultdict(lambda: [0, 0])
for path in sorted(glob.glob('trials/jobs/*.json')):
    d = json.load(open(path, encoding='utf-8-sig'))
    for row in (d.get('result') or {}).get('rows', []):
        case = row['case']
        per[case][1] += 1
        if not row['base_passed']:
            per[case][0] += 1

out = {}
for case, (fails, n) in sorted(per.items()):
    if n >= 3 and fails == n:
        out[case] = {'runs': n, 'base_fails': fails}
print(json.dumps(out, indent=2))
json.dump(out, open('trials/evolution/screen-shortlist.json', 'w', encoding='utf-8'), indent=2)