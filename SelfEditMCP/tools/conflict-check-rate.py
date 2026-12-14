"""Measure how often each leg performs an explicit preference-conflict check, by verdict."""
import glob
import json
import re
from collections import Counter

PAT = re.compile(r'(conflict|preferred over|preference)', re.I)
tally = Counter()
for path in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(path, encoding='utf-8-sig'))
    except Exception:
        continue
    for p in d.get('pairs') or []:
        v = p.get('verdict') or 'no-verdict'
        for side in ('base', 'candidate'):
            leg = p.get(side) or {}
            text = leg.get('content') or ''
            tally[(v, side, bool(PAT.search(text)))] += 1

for key in sorted(tally):
    print('%-14s %-9s conflict_check=%-5s n=%d' % (key[0], key[1], key[2], tally[key]))