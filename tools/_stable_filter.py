import glob
import json
from collections import defaultdict, Counter

votes = defaultdict(list)
for path in glob.glob('trials/*/result.json'):
    try:
        d = json.load(open(path, encoding='utf-8-sig'))
    except Exception:
        continue
    trial = path.split('\\')[-2]
    for pair in d.get('pairs') or []:
        case, verdict = pair.get('case'), pair.get('verdict')
        if case and verdict and (trial, case) not in votes[case]:
            votes[case].append((trial, verdict))

sel = [(c, len(e), sorted({x[1] for x in e})) for c, e in votes.items() if len(e) >= 3 and len({x[1] for x in e}) == 1]
print('unanimous_total', len(sel))
print('by_verdict', dict(Counter(s[2][0] for s in sel)))
non_tie = [s for s in sel if s[2][0] != 'tie']
print('non_tie', non_tie[:12])