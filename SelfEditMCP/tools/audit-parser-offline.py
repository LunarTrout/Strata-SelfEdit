import json, os

tid = 'fb8a81be0e4e07327771ac01'
for case in ('dyck-0-r0', 'dyck-0-r1', 'word-sorting-control'):
    p = os.path.join('trials', tid, case + '.base.json')
    if not os.path.exists(p):
        print(case, 'missing artifact')
        continue
    d = json.load(open(p, encoding='utf-8'))
    out = str(d.get('content') or '')
    lines = [x.strip() for x in out.splitlines() if x.strip()]
    expected = (d.get('oracle') or {}).get('answer')
    print(case, '| expected:', repr(expected), '| first:', repr(lines[0][:60]) if lines else None,
          '| last:', repr(lines[-1][:60]) if lines else None)