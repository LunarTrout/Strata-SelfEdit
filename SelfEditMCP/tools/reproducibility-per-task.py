"""Noise floor of the local criterion within one task: how stable are its values across repeats?"""
import glob, importlib.util, json
from collections import defaultdict

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


def cats(path):
    try:
        d = json.load(open(path, encoding='utf-8-sig'))
    except Exception:
        return None
    if not isinstance(d, dict):
        return None
    fl = d.get('files') or {}
    if 'task.json' not in fl or not fl.get('answer.json'):
        continue_placeholder = None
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
    missing = extra = 0
    for i in range(n * n):
        y, x = divmod(i, n)
        g = got[i] if i < len(got) else None
        if g == exp[i]:
            continue
        if test[y][x] == 0 and exp[i] == 0:
            extra += 1
        elif test[y][x] != exp[i] and g == test[y][x]:
            missing += 1
    return elc.score(path)['test_match'], missing, extra


groups = defaultdict(list)
for f in glob.glob('trials/*/*.base.json'):
    parts = f.replace('\\', '/').split('/')
    key = (parts[1])
    r = cats(f)
    if r:
        groups[key].append(r)

rows = [(k, v) for k, v in groups.items() if len(v) >= 2]
def sd(xs):
    m = sum(xs) / len(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5 if len(xs) > 1 else 0.0
rows.sort(key=lambda kv: -len(kv[1]))
print('trials with >=2 validated legs:', len(rows))
for k, v in rows[:6]:
    tm = [a for a, _, _ in v]
    ms = [b for _, b, _ in v]
    print('%s n=%d test_match sd=%.4f range=[%.3f,%.3f] missing mean=%.2f sd=%.2f' % (
        k, len(v), sd(tm), min(tm), max(tm), sum(ms) / len(ms), sd(ms)))