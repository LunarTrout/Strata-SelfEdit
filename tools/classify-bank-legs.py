"""Error categories on the capture-bank trials only (these have activations for the CPU predictor)."""
import glob, importlib.util, json
from collections import Counter

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


ids = {'2f416d92647512600f5627fc', '9f82bc6462b1e604278c1570', 'b25a78ad19dfe4624258359e',
       'b8f61c4d1e2a3b0601cfe7c2', 'ba4d46180b868e4ccce81719'}
counts = Counter()
rows = []
for tid in sorted(ids):
    for f in glob.glob('trials/%s/*.base.json' % tid):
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
            counts['no_train_key'] += 1
            continue
        square = [p for p in task['train'] if len(p['input']) == len(p['input'][0]) and len(p['output']) == len(p['input'])]
        per, fate, unchanged = elc.infer_offsets(square)
        if sum(1 for p in square if elc.apply_rule(p['input'], per, fate, unchanged) == p['output']) != len(square):
            counts['rule_unvalidated'] += 1
            continue
        test = task['test'][0]['input']
        if len(test) != len(test[0]):
            counts['ragged'] += 1
            continue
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
        counts.update(dict(extra=extra, missing=missing, wrongval=wrongval))
        rows.append((tid, f.split('\\')[-1], extra, missing, wrongval))

print('bank legs classified', len(rows), 'counts', dict(counts))
for r in rows:
    print('  ', r)