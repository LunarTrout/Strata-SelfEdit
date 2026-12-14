import glob, json, os

for p in sorted(glob.glob('trials/*/state.json')):
    tid = p.split(os.sep)[1]
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        continue
    by_case = {}
    for c in (d.get('cases') or []):
        if str(c.get('phase', '')).endswith('graded'):
            by_case.setdefault(c['case'], []).append(c['verdict'])
    groups = {k: v for k, v in by_case.items() if len(v) > 1}
    if not groups:
        continue
    answers = {}
    for case in list(groups)[:6]:
        f = os.path.join('trials', tid, case + '.base.json')
        if os.path.exists(f):
            try:
                dd = json.load(open(f, encoding='utf-8'))
                files = dd.get('files') or {}
                key = [k for k in files if 'answer' in str(k).lower()]
                answers[case] = str(files[key[0]])[:80] if key else str(dd.get('content'))[:80]
            except Exception:
                answers[case] = 'unreadable'
    vals = set(answers.values())
    print(len(vals), tid, groups, sorted(set(answers.values()))[:4])