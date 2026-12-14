"""Rank adapters by CONFIRMED paired outcomes only (win - loss), with the evidence needed to reuse them.

A child built on an adapter with no confirmed pairs is a guess; this list is the non-guess parent pool.
"""
import json, glob
from collections import defaultdict

stats = defaultdict(lambda: defaultdict(int))
cases = defaultdict(set)
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    adapter = d.get('adapter_id') or (d.get('summary') or {}).get('adapter')
    for e in (d.get('pairs') or []):
        if not isinstance(e, dict):
            continue
        verdict = str(e.get('verdict', '?')).lower()
        if not adapter:
            continue
        stats[adapter][verdict] += 1
        cases[adapter].add(e.get('case'))

rows = []
for adapter, s in stats.items():
    informative = s['win'] + s['loss']
    rows.append((adapter, s['win'], s['loss'], s['tie'], s['both_failed'], len(cases[adapter])))
rows.sort(key=lambda r: (-(r[1] - r[2]), -r[1]))
print('adapter | win | loss | tie | both_failed | distinct cases')
for r in rows[:14]:
    print(f"{r[0][:24]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]}")
usable = [r for r in rows if r[1] + r[2] >= 4]
print('adapters with >=4 informative pairs:', len(usable))