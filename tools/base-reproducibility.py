"""Check base-leg reproducibility: same bundle+case, counted trials, differing verdicts."""
import glob
import json
from collections import defaultdict

per = defaultdict(list)
for path in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(path, encoding='utf-8-sig'))
    except Exception:
        continue
    tid = d.get('trial_id')
    for p in d.get('pairs') or []:
        params = p.get('params') or {}
        effort = params.get('reasoning_effort') or (params.get('plan') or {}).get('reasoning_effort')
        base = p.get('base') or {}
        per[(p.get('case'), effort)].append((tid, p.get('verdict'), base.get('cached'), (base.get('usage') or {}).get('total_tokens')))

for key, runs in sorted(per.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))):
    verdicts = {r[1] for r in runs}
    if len(runs) > 1 and 'pass' in verdicts and 'fail' in verdicts:
        print('%s %s runs=%d verdicts=%s cached=%s tokens=%s' % (key[0], key[1], len(runs), [r[1] for r in runs], [r[2] for r in runs], [r[3] for r in runs]))