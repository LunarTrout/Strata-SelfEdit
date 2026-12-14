"""Trials that have BOTH an omission-dominated leg and per-layer activation captures."""
import glob, importlib.util, json, os

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


def categories(path):
    try:
        d = json.load(open(path, encoding='utf-8-sig'))
    except Exception:
        return None
    if not isinstance(d, dict):
        return None
    fl = d.get('files') or {}
    if 'task.json' not in fl or not fl.get('answer.json'):
        return None
    task = json.loads(fl['task.json'])
    if 'train' not in task or not task.get('test'):
        return None
    square = [p for p in task['train'] if len(p['input']) == len(p['input'][0]) and len(p['output']) == len(p['input'])]
    per, fate, unchanged = elc.infer_offsets(square)
    if sum(1 for p in square if elc.apply_rule(p['input'], per, fate, unchanged) == p['output']) != len(square):
        return None
    test = task['test'][0]['input']
    if len(test) != len(test[0]):
        return None
    pred = elc.apply_rule(test, per, fate, unchanged)
    got = flatten(json.loads(fl['answer.json']))
    exp = [c for r in pred for c in r]
    n = len(test)
    extra = missing = wrongval = 0
    for i in range(n * n):
        y, x = divmod(i, n)
        g = got[i] if i < len(got) else None
        if g == exp[i]:
            continue
        if test[y][x] == 0 and exp[i] == 0:
            extra += 1
        elif test[y][x] != exp[i] and g == test[y][x]:
            missing += 1
        else:
            wrongval += 1
    return extra, missing, wrongval


hits = []
for tid_dir in sorted(glob.glob('trials/*')):
    if not os.path.isdir(tid_dir):
        continue
    tid = tid_dir.replace('\\', '/').split('/')[-1]
    captured = bool(glob.glob('trials/%s/preaction-tile.json' % tid)) or len(list(glob.glob('trials/%s/L*.logits' % tid))) > 0
    if not captured:
        continue
    for f in glob.glob('trials/%s/*.base.json' % tid):
        c = categories(f)
        if c and c[1] >= 2 and c[1] >= c[0]:
            hits.append((tid, f.split('\\')[-1], c))

print('capture trials with omission-dominated leg:', len(hits))
for h in hits[:8]:
    print('  ', h)