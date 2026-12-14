"""Noise floor of the local criterion on identical inputs, taken from archived repeats."""
import glob, importlib.util, json
from collections import defaultdict

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)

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
    parts = f.replace('\\', '/').split('/')
    tid, case = parts[1], parts[2][:-len('.base.json')]
    s = elc.score(f)
    if not s['rule_reproduces_all_train'] or s['test_match'] is None:
        continue
    groups[(len(fl['task.json']), hash(fl['task.json']))].append(
        (verdicts.get((tid, case, 'base')), s['test_match'], d.get('completion_tokens') or (d.get('usage') or {}).get('completion_tokens')))

for key, legs in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:2]:
    vals = [l[1] for l in legs]
    mean = sum(vals) / len(vals)
    var = sum((v - mean) ** 2 for v in vals) / max(len(vals) - 1, 1)
    print('n=%d mean=%.4f sd=%.4f min=%.4f max=%.4f perfect=%d' % (
        len(vals), mean, var ** 0.5, min(vals), max(vals), sum(1 for v in vals if v == 1.0)))
    by_verdict = defaultdict(list)
    for v, tm, _ in legs:
        by_verdict[v].append(tm)
    for v, xs in by_verdict.items():
        m = sum(xs) / len(xs)
        sd = (sum((x - m) ** 2 for x in xs) / max(len(xs) - 1, 1)) ** 0.5
        print('   verdict=%s n=%d mean=%.4f sd=%.4f' % (v, len(xs), m, sd))