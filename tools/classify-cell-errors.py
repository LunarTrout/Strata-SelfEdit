"""Is over-application the dominant error class? Categories counted across archived failing legs."""
import glob, importlib.util, json
from collections import Counter

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


counts = Counter()
per_leg = []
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
    if not square:
        continue
    per, fate, unchanged = elc.infer_offsets(square)
    fits = sum(1 for p in square if elc.apply_rule(p['input'], per, fate, unchanged) == p['output'])
    if fits != len(square):
        counts['rule_unvalidated'] += 1
        continue
    test = task['test'][0]['input']
    if len(test) != len(test[0]):
        counts['ragged_test'] += 1
        continue
    pred = elc.apply_rule(test, per, fate, unchanged)
    got = flatten(json.loads(fl['answer.json']))
    exp = [c for r in pred for c in r]
    n = len(test)
    extra = missing = wrongval = 0
    for i in range(n * n):
        y, x = divmod(i, n)
        e_in, e_exp, g = test[y][x], exp[i], got[i] if i < len(got) else None
        if g == e_exp:
            continue
        if e_in == 0 and e_exp == 0:
            extra += 1
        elif e_in != e_exp and g == e_in:
            missing += 1
        else:
            wrongval += 1
    counts.update(dict(extra=extra, missing=missing, wrongval=wrongval))
    per_leg.append((f.split('\\')[-2], f.split('\\')[-1], extra, missing, wrongval))

print('category totals', dict(counts))
tot = counts['extra'] + counts['missing'] + counts['wrongval']
if tot:
    print('share extra=%.3f missing=%.3f wrong=%.3f' % (counts['extra'] / tot, counts['missing'] / tot, counts['wrongval'] / tot))
legs_with_extra = sum(1 for l in per_leg if l[2] > 0)
print('legs counted', len(per_leg), 'with_extra', legs_with_extra)