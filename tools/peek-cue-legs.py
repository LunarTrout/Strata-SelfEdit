import json, re

suites = {}
for f in sorted(__import__('glob').glob('bench/*.json')):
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


d = json.load(open('trials/63064c36280fe791f768cf70/result.json', encoding='utf-8'))
for e in d.get('baseline', []):
    case = e['case']
    gold = suites.get(case, '')
    content = (e.get('base') or {}).get('content') or ''
    boxed = re.findall(r'\\boxed\{([^}]*)\}', content)
    lines = [x.strip() for x in content.splitlines() if x.strip()]
    print('==', case, 'gold=', repr(gold)[:50])
    print('   boxed:', [b[:40] for b in boxed][-3:])
    print('   last line:', repr(lines[-1][:100]) if lines else None)
    print('   boxed match gold:', any(norm(b) == norm(gold) for b in boxed) if boxed and gold else False)