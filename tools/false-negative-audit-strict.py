import json, glob, re
from collections import Counter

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


hits_strict = 0
misses = 0
by_case = Counter()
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
        golds = [g for g in suites.get(case, []) if len(norm(g)) >= 6]
        if not golds or verdict in ('pass', 'win'):
            continue
        for side in ('base', 'candidate'):
            content = (e.get(side) or {}).get('content') or ''
            if len(content) < 50:
                continue
            nc = norm(content)
            if any(norm(g) in nc for g in golds):
                hits_strict += 1
                by_case[case] += 1
            else:
                misses += 1

print('strict audit (gold normalized length >= 6): hit=%d miss=%d' % (hits_strict, misses))
for c, n in by_case.most_common(8):
    print(n, c)