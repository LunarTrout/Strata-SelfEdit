"""Workspace cases whose parent legs disagreed across trials — candidate sources of contrast."""
import glob, json, sys
from collections import defaultdict
from pathlib import Path

runtime = sys.argv[1] if len(sys.argv) > 1 else None
stats = defaultdict(lambda: {'pass': 0, 'fail': 0, 'trials': set()})
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    ident = ((d.get('summary') or {}).get('identity') or {})
    if runtime and ident.get('trial_runtime') != runtime:
        continue
    tid = Path(f).parent.name
    for e in (d.get('baseline') or []) + (d.get('pairs') or []):
        if not isinstance(e, dict):
            continue
        graders = e.get('base_graders') or []
        if not graders or not any(g['id'].startswith('workspace') for g in graders):
            continue
        case = e['case']
        if case.startswith('probe-'):
            continue
        stats[case]['pass' if all(g['passed'] for g in graders) else 'fail'] += 1
        stats[case]['trials'].add(tid)

rows = [(c, s['pass'], s['fail'], len(s['trials'])) for c, s in stats.items() if s['pass'] and s['fail']]
rows.sort(key=lambda r: -min(r[1], r[2]))
print('unstable workspace cases:', len(rows))
for r in rows[:10]:
    print(r)