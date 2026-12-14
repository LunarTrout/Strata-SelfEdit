"""Tasks whose repeats split into perfect and imperfect answers: usable per-task contrasts, no GPU."""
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
    got = flatten(json.loads(fl['answer.json']))
    pred = [c for r in elc.apply_rule(test, per, fate, unchanged) for c in r]
    perfect = 1.0 if got[:len(pred)] == pred else 0.0
    groups[(len(fl['task.json']), hash(fl['task.json']))].append((f.replace('\\', '/').split('/')[1], perfect))

splits = [(k, v) for k, v in groups.items() if len(v) >= 3 and len({p for _, p in v}) == 2]
print('validated task groups:', len(groups), 'with >=3 legs and a split:', len(splits))
for k, v in sorted(splits, key=lambda kv: -len(kv[1]))[:6]:
    perf = sum(p for _, p in v)
    print('  trial=%s legs=%d perfect=%d' % (v[0][0], len(v), perf))