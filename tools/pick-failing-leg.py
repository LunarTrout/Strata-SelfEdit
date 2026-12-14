"""Pick one archived leg of the transition-a class whose answer is verifiably wrong, with its trial id."""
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

groups = defaultdict(list)
for f in glob.glob('trials/*/*.json'):
    if not f.endswith('.base.json'):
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
    tid, case = parts[1], parts[2][:-len('.base.json')]
    key = (len(fl['task.json']), hash(fl['task.json']))
    s = elc.score(f)
    groups[key].append((tid, case, verdicts.get((tid, case, 'base')), s['test_match'], s['rule_reproduces_all_train']))

for key, legs in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:3]:
    validated = [l for l in legs if l[4]]
    wrong = [l for l in validated if l[3] is not None and l[3] < 1.0]
    print('group legs=%d validated=%d below_perfect=%d' % (len(legs), len(validated), len(wrong)))
    for l in wrong[:4]:
        print('   trial=%s case=%s verdict_base=%s test_match=%s' % (l[0], l[1], l[2], l[3]))