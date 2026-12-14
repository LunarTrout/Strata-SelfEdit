"""How many repeats per arm does the local criterion need to resolve a given effect?"""
import glob, importlib.util, json
from collections import defaultdict

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


groups = defaultdict(list)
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
    s = elc.score(f)
    groups[f.replace('\\', '/').split('/')[1]].append(s['test_match'])


def sd(xs):
    m = sum(xs) / len(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5 if len(xs) > 1 else None


sds = [sd(v) for v in groups.values() if len(v) >= 3]
sds = [s for s in sds if s is not None and s > 0]
sds.sort()
typical = sds[len(sds) // 2] if sds else 0.1
print('tasks with >=3 validated legs:', len(sds), 'median sd=%.4f' % typical)
for delta in (0.05, 0.10, 0.20):
    n = 2 * (2.8 * typical / delta) ** 2
    print('effect %.2f -> repeats per arm ~%d (power .8/.95 approx, two-sided)' % (delta, int(n) + 1))
perfect_rates = [sum(1 for x in v if x == 1.0) / len(v) for v in groups.values() if len(v) >= 3]
print('mean perfect-answer rate=%.3f over %d tasks' % (sum(perfect_rates) / max(len(perfect_rates), 1), len(perfect_rates)))