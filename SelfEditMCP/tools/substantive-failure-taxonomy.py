import json, glob, re
from collections import Counter

suites = {}
for f in sorted(glob.glob('bench/*.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('target') is not None:
            suites.setdefault(c['id'], str(c['target']))


def norm(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


def last_line(t):
    lines = [x.strip() for x in t.splitlines() if x.strip()]
    return lines[-1] if lines else ''


cnt = Counter()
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
        gold = suites.get(case)
        if gold is None or verdict in ('pass', 'win'):
            continue
        for side in ('base', 'candidate'):
            content = (e.get(side) or {}).get('content') or ''
            if len(content) < 50:
                continue
            ng, ll = norm(gold), norm(last_line(content))
            if not ng:
                continue
            if ll == ng or ng in ll:
                continue
            if ng in norm(content):
                kind = 'gold_in_body'
            elif len(content) < 120:
                kind = 'stub'
            else:
                kind = 'no_answer'
            cnt[kind] += 1
            by_case[(kind, case)] += 1

print(cnt.most_common())
for k, v in sorted(by_case.items(), key=lambda x: -x[1])[:10]:
    print(v, k)