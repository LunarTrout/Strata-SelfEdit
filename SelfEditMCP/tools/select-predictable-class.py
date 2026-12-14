"""Pick the class where the local criterion separates passes from failures across repeats of one task."""
import glob, importlib.util, json
from collections import defaultdict

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


verdicts = {}
for rj in glob.glob('trials/*/result.json'):
    tid = rj.split('\\')[0].split('/')[-1]
    try:
        d = json.load(open(rj, encoding='utf-8-sig'))
    except Exception:
        continue
    for e in (d.get('baseline') or []) + (d.get('pairs') or []):
        if isinstance(e, dict) and 'case' in e:
            graders = e.get('base_graders') or e.get('graders') or []
            if graders:
                verdicts[(tid, e['case'])] = bool(all(g.get('passed') for g in graders))

groups = defaultdict(list)
for f in glob.glob('trials/*/*.json'):
    if f.endswith('result.json'):
        continue
    try:
        d = json.load(open(f, encoding='utf-8-sig'))
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    fl = d.get('files') or {}
    if 'task.json' not in fl or not fl.get('answer.json'):
        continue
    parts = f.replace('\\', '/').split('/')
    tid, case = parts[1], parts[2].rsplit('.base', 1)[0].rsplit('.candidate', 1)[0]
    key = (len(fl['task.json']), hash(fl['task.json']))
    s = elc.score(f)
    groups[key].append((tid, case, verdicts.get((tid, case)), s['rule_reproduces_all_train'], s['test_match'],
                         tuple(flatten(json.loads(fl['answer.json'])))))

best = []
for key, legs in groups.items():
    validated = [l for l in legs if l[3]]
    passed = {tuple(l[4:5]) for l in validated if l[2] is True}
    failed = {tuple(l[4:5]) for l in validated if l[2] is False}
    distinct_answers = len({l[5] for l in validated})
    best.append((len(validated), len(failed), len(passed), distinct_answers, key[1], validated[:2]))
best.sort(key=lambda r: (-r[1], -r[0]))
print('groups', len(best))
for r in best[:8]:
    print('legs=%d fail=%d pass=%d distinct=%d' % (r[0], r[1], r[2], r[3]), r[5])