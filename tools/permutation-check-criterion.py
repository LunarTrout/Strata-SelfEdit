"""Is the local criterion informative beyond label shuffling? Permutation test, no GPU."""
import glob, importlib.util, json, random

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

data = []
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
    parts = f.replace('\\', '/').split('/')
    v = verdicts.get((parts[1], parts[2][:-len('.base.json')], 'base'))
    if v is None:
        continue
    s = elc.score(f)
    data.append((s['test_match'], v))

def auc(pairs):
    pos = [t for t, v in pairs if v]
    neg = [t for t, v in pairs if not v]
    if not pos or not neg:
        return None
    wins = sum(1 for p in pos for n in neg if p > n) + 0.5 * sum(1 for p in pos for n in neg if p == n)
    return wins / (len(pos) * len(neg))

observed = auc(data)
rng = random.Random(0)
null = []
for _ in range(200):
    shuffled = [(t, v) for t, (_, v) in zip(data, rng.sample(data, len(data)))]
    null.append(auc(shuffled))
print('n=%d pass=%d fail=%d observed_auc=%.4f' % (len(data), sum(1 for _, v in data if v), sum(1 for _, v in data if not v), observed))
print('null mean=%.4f sd=%.4f max=%.4f exceedances=%d' % (
    sum(null) / len(null),
    (sum((x - sum(null) / len(null)) ** 2 for x in null) / (len(null) - 1)) ** 0.5,
    max(null), sum(1 for x in null if x >= observed)))