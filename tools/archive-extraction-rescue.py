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


cnt = Counter()
by_verdict = Counter()
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or d.get('baseline') or []):
        if not isinstance(e, dict):
            continue
        verdict = str(e.get('verdict', '?')).lower()
        gold = suites.get(e.get('case'))
        if gold is None:
            continue
        ng = norm(gold)
        for side in ('base', 'candidate'):
            content = (e.get(side) or {}).get('content') or ''
            if len(content) < 50 or not ng:
                continue
            boxed = re.findall(r'\\boxed\{([^}]*)\}', content)
            match_boxed = any(norm(b) == ng for b in boxed)
            match_line = norm([x.strip() for x in content.splitlines() if x.strip()][-1] if content.strip() else '') == ng
            cnt[(verdict, 'boxed' if match_boxed else ('line' if match_line else 'none'))] += 1
            if verdict not in ('pass', 'win') and (match_boxed or match_line):
                by_verdict[verdict] += 1

print('counts by (verdict, extraction):')
for k, v in sorted(cnt.items()):
    print(' ', k, v)
print('non-pass legs rescued by extraction:', by_verdict.most_common())