"""Trials on the current runtime with a reproducible workspace failure and a separate passing control."""
import glob, json, sys
from pathlib import Path

runtime = sys.argv[1]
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
    fails = [c for c, v in outcomes.items() if not v]
    passes = [c for c, v in outcomes.items() if v]
    if fails and passes:
        print(Path(f).parent.name, 'fail=', fails[:3], 'pass=', passes[:3])