"""Which workspace trials give usable contrast material on the current runtime (pass and fail legs)?"""
import json, glob, sys
from pathlib import Path

runtime = sys.argv[1] if len(sys.argv) > 1 else None
rows = []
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
        for side in ('base', 'candidate'):
            leg = e.get(side) or {}
            graders = e.get(f'{side}_graders') or []
            if not graders:
                continue
            ids = [g['id'] for g in graders]
            if any(i.startswith('workspace') for i in ids):
                rows.append((tid[:8], e['case'], side, all(g['passed'] for g in graders)))
                break

print('workspace legs:', len(rows))
for r in rows[:14]:
    print(r)