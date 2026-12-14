import json, glob, re, sys

trial = sys.argv[1] if len(sys.argv) > 1 else '89ffe21f7d98d6ab2df9708c'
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
d = json.load(open(f'trials/{trial}/result.json', encoding='utf-8'))
for e in d.get('pairs') or d.get('baseline') or []:
    gold = suites.get(e['case'], '')
    out = {}
    for side in ('base', 'candidate'):
        leg = e.get(side) or {}
        content = leg.get('content') or ''
        boxed = re.findall(r'boxed\{([^}]*)\}', content)
        lines = [x.strip() for x in content.splitlines() if x.strip()]
        out[side] = {'verdict': e.get('verdict'), 'tok': (leg.get('usage') or {}).get('completion_tokens'),
                     'gold_in_boxed': any(n(x) == n(gold) for x in boxed) if gold else None,
                     'gold_in_line': bool(gold) and n(gold) in n(lines[-1]) if lines else False,
                     'last': lines[-1][:50] if lines else ''}
    print(e['case'], json.dumps(out, ensure_ascii=False))