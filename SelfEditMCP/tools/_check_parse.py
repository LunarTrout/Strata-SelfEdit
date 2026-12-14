import json
r = json.load(open('trials/991625a8' + '')) if False else None
import glob
cands = glob.glob('trials/*/result.json')
for p in cands:
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        if pr.get('case','').startswith('logic-185') or '185' in pr.get('case',''):
            print(p, pr.get('case'), 'base.passed=', (pr.get('base') or {}).get('passed'), 'cand.passed=', (pr.get('candidate') or {}).get('passed'), 'verdict=', pr.get('verdict'))