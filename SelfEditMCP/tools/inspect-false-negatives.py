import json, glob, re

suites = {}
for f in glob.glob('bench/*.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    cases = d.get('cases') if isinstance(d, dict) else d
    for case in (cases or []):
        if not isinstance(case, dict):
            continue
        gold = case.get('answer') or case.get('expected') or case.get('target')
        if case.get('id') and gold is not None:
            suites.setdefault(case['id'], []).append(str(gold))


def norm(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


shown = 0
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or d.get('baseline') or []):
        if not isinstance(e, dict):
            continue
        verdict = str(e.get('verdict', '?')).lower()
        case = e.get('case')
        golds = suites.get(case)
        if not golds or verdict == 'pass' or verdict == 'win':
            continue
        for side in ('base', 'candidate'):
            L = e.get(side) or {}
            content = L.get('content') or ''
            if len(content) < 50:
                continue
            nc = norm(content)
            for g in golds:
                ng = norm(g)
                if ng and ng in nc:
                    idx = nc.find(ng)
                    print('==', case, verdict, side, 'gold=', repr(g)[:60])
                    print('   ctx=', content[max(0, idx - 60):idx + 80].replace('\n', ' | ')[:180])
                    shown += 1
                    break
            if shown >= 8:
                raise SystemExit