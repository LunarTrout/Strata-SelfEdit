"""Which cases give a usable signal: base legs that reliably pass (retention set) and
reproducible base failures (target set).  Only these can distinguish a candidate from noise."""
import json, glob
from collections import defaultdict

stats = defaultdict(lambda: defaultdict(int))
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    entries = d.get('pairs') or []
    for e in entries:
        if not isinstance(e, dict):
            continue
        case = e.get('case')
        stats[case]['pairs'] += 1
        base_legs = [g for g in (e.get('base_graders') or []) if isinstance(g, dict)]
        cand_legs = [g for g in (e.get('candidate_graders') or []) if isinstance(g, dict)]
        if base_legs:
            stats[case]['base_pass' if all(g.get('passed') for g in base_legs) else 'base_fail'] += 1
        if cand_legs:
            stats[case]['cand_pass' if all(g.get('passed') for g in cand_legs) else 'cand_fail'] += 1

rows = []
for case, s in stats.items():
    total = s['pairs']
    if total < 3:
        continue
    rows.append((case, total, s['base_pass'], s['base_fail'], s['both_fail']))
rows.sort(key=lambda r: (-r[2], r[0]))
print('case | pairs | base_pass | base_fail | both_fail')
for r in rows[:18]:
    print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]}")
retention = [r for r in rows if r[2] >= 3]
targets = [r for r in rows if r[3] + r[4] >= 4 and r[2] == 0]
print('RETENTION candidates (base pass>=3):', len(retention), [r[0] for r in retention][:8])
print('TARGET candidates (no base pass):', len(targets), [r[0] for r in targets][:8])