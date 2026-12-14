"""Legs dominated by omitted cells (missing class) across different trials, with their scores."""
import glob, importlib.util, json

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


verdicts = {}
for rj in glob.glob('trials/*/result.json'):
    tid = rj.replace('\\', '/').split('/')[1]
    try:
        d = json.load(open(rj, encoding='utf-8-sig'))
    except Exception:
        continue
    for e in (d.get('baseline') or []) + (d.get('pairs') or []):
        if isinstance(e, dict) and 'case' in e:
            graders = e.get('base_graders') or e.get('graders') or []
            if graders:
                verdicts[(tid, e['case'], 'base')] = bool(all(x.get('passed') for x in graders))

seen = {}
for f in glob.glob('trials/*/*.base.json'):
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    fl = d.get('files') or {}
    if 'task.json' not in fl or not fl.get('answer.json'):
        continue
    task = json.loads(fl['task.json'])
    if 'train' not in task or not task.get('test'):
        continue
    square = [p for p in task['train'] if len(p['input']) == len(p['input'][0]) and len(p['output']) == len(p['input'])]
    per, fate, unchanged = elc.infer_offsets(square)
    if sum(1 for p in square if elc.apply_rule(p['input'], per, fate, unchanged) == p['output']) != len(square):
        continue
    test = task['test'][0]['input']
    if len(test) != len(test[0]):
        continue
    pred = elc.apply_rule(test, per, fate, unchanged)
    got = flatten(json.loads(fl['answer.json']))
    exp = [c for r in pred for c in r]
    n = len(test)
    extra = missing = 0
    for i in range(n * n):
        y, x = divmod(i, n)
        g = got[i] if i < len(got) else None
        if g == exp[i]:
            continue
        if test[y][x] == 0 and exp[i] == 0:
            extra += 1
        elif test[y][x] != exp[i] and g == test[y][x]:
            missing += 1
    parts = f.replace('\\', '/').split('/')
    tid, case = parts[1], parts[2][:-len('.base.json')]
    if missing >= 2:
        seen[(tid, case)] = (missing, extra, verdicts.get((tid, case, 'base')))

rows = sorted(seen.items(), key=lambda kv: -kv[1][0])
print('legs with missing>=2:', len(rows))
for (tid, case), v in rows[:6]:
    print('trial=%s case=%s missing=%d extra=%d verdict_base=%s' % (tid, case, v[0], v[1], v[2]))