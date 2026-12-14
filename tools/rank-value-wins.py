import glob, json, os

for p in sorted(glob.glob('trials/*/state.json')):
    tid = p.split(os.sep)[1]
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        continue
    cases = d.get('cases') or []
    verdicts = {c['case']: c.get('verdict') for c in cases if c.get('verdict')}
    if 'win' not in verdicts.values():
        continue
    print(tid, verdicts)