import json, re

d = json.load(open('trials/c6ef6cdb2d4dea5115a3e0d8/result.json', encoding='utf-8'))
suites = {}
for f in sorted(__import__('glob').glob('bench/*.json')):
    try:
        b = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = b.get('cases') if isinstance(b, dict) else b
    for c in (lst or []):
        if isinstance(c, dict) and c.get('target') is not None:
            suites.setdefault(c['id'], str(c['target']))

norm = lambda s: ''.join(ch for ch in s.lower() if ch.isalnum())
for e in d.get('baseline', []):
    case = e.get('case')
    gold = suites.get(case, '')
    content = (e.get('base') or {}).get('content') or ''
    print('==', case, 'verdict', e.get('verdict'), 'gold=', repr(gold)[:60])
    print('   tail:', content[-200:].replace('\n', ' | '))
    print('   strict_contains_gold:', norm(gold) in norm(content) if gold else None)