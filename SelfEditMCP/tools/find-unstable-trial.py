"""Trials on the current runtime whose workspace legs disagree, to use as contrast sources."""
import glob, json, sys
from pathlib import Path

runtime = sys.argv[1]
want = set(sys.argv[2:]) or {'transition-b', 'arc-r0', 'arc-r1', 'cross-task-regression'}
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    ident = ((d.get('summary') or {}).get('identity') or {})
    if ident.get('trial_runtime') != runtime:
        continue
    outcomes = {}
    for e in (d.get('baseline') or []) + (d.get('pairs') or []):
        if not isinstance(e, dict):
            continue
        graders = e.get('base_graders') or []
        if graders and any(g['id'].startswith('workspace') for g in graders):
            outcomes[e['case']] = bool(all(g['passed'] for g in graders))
    hits = {k: v for k, v in outcomes.items() if k in want}
    if len(hits) >= 2 and len({hits.values()}) == 2:
        print(Path(f).parent.name, hits)