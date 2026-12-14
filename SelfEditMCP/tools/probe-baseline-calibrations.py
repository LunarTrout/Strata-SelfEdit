import glob, json, subprocess, os

ids = sorted(glob.glob('trials/*/state.json'))
good = []
for p in ids:
    tid = p.split(os.sep)[1]
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        continue
    if (d.get('summary') or {}).get('mode') != 'baseline':
        continue
    verdicts = {}
    for c in (d.get('cases') or []):
        if c.get('phase', '').endswith('graded'):
            verdicts[c['case']] = c['verdict']
    fails = [k for k, v in verdicts.items() if v == 'fail']
    passes = [k for k, v in verdicts.items() if v == 'pass']
    if len(fails) >= 2 and passes:
        good.append((tid, verdicts))
for tid, v in good:
    print(tid, v)
print('candidates:', len(good))