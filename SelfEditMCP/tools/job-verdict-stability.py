"""Per-case verdict stability across repeated quick_eval jobs on the same adapter."""
import glob
import json
from collections import defaultdict

per = defaultdict(dict)
for path in sorted(glob.glob('trials/jobs/*.json')):
    d = json.load(open(path, encoding='utf-8-sig'))
    aid = d.get('adapter_id') or 'unknown'
    for row in (d.get('result') or {}).get('rows', []):
        per[aid].setdefault(row['case'], []).append((row['verdict'], row['base_tokens'], row['candidate_tokens']))

for aid, cases in sorted(per.items()):
    for case, runs in sorted(cases.items()):
        if len(runs) > 1:
            verdicts = [r[0] for r in runs]
            toks = [(r[1], r[2]) for r in runs]
            print('%s %s repeats=%d verdicts=%s tokens=%s' % (aid[:8], case, len(runs), verdicts, toks))