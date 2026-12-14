import json, glob, re

suites = {}
for f in glob.glob('bench/*.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('target') is not None:
            suites.setdefault(c['id'], str(c['target']))

n = lambda s: re.sub(r'[^a-z0-9]+', '', s.lower())
d = json.load(open('trials/521f04975657b76f80259f6d/result.json', encoding='utf-8'))
rescued = 0
for e in d.get('baseline', []):
    content = (e.get('base') or {}).get('content') or ''
    gold = suites.get(e['case'], '')
    boxed = re.findall(r'boxed\{([^}]*)\}', content)
    match = any(n(x) == n(gold) for x in boxed) if gold else False
    lines = [x.strip() for x in content.splitlines() if x.strip()]
    last = lines[-1] if lines else ''
    print(e['case'], 'gold=', repr(gold)[:26], 'boxed_match=', match, 'last=', repr(last[:40]))
    rescued += int(match)
print('rescued by extraction:', rescued, 'of', len(d.get('baseline', [])))