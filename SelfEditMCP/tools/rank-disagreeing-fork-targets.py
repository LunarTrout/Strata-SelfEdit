import glob, json, os

rows = []
for p in sorted(glob.glob('trials/*/state.json')):
    tid = p.split(os.sep)[1]
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        continue
    graded = [c for c in (d.get('cases') or []) if str(c.get('phase', '')).endswith('graded')]
    by_case = {}
    for c in graded:
        by_case.setdefault(c['case'], []).append(c['verdict'])
    fails = [k for k, v in by_case.items() if len(v) == 1 and v[0] == 'fail']
    if not fails:
        continue
    ans = {}
    for case in fails:
        f = os.path.join('trials', tid, case + '.base.json')
        if os.path.exists(f):
            try:
                dd = json.load(open(f, encoding='utf-8'))
                files = dd.get('files') or {}
                key = [k for k in files if 'answer' in str(k)]
                ans[case] = str(files[key[0]])[:160] if key else None
            except Exception:
                ans[case] = 'unreadable'
    vals = set(v for v in ans.values() if v)
    rows.append((len(vals), tid, sorted(ans)[:4]))

rows.sort(reverse=True)
for n, tid, cases in rows[:8]:
    print(n, tid, cases)
print('total single-fail trials:', len(rows))