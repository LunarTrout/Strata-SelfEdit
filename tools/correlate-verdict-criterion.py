"""Does the local criterion track the grader? Agreement measured on archived legs, no GPU."""
import glob, importlib.util, json
from collections import Counter, defaultdict

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)

cells = []
for rj in glob.glob('trials/*/result.json'):
    tid = rj.replace('\\', '/').split('/')[1]
    try:
        d = json.load(open(rj, encoding='utf-8-sig'))
    except Exception:
        continue
    graders_by_case = {}
    for e in (d.get('baseline') or []) + (d.get('pairs') or []):
        if isinstance(e, dict) and 'case' in e:
            g = e.get('base_graders') or e.get('graders') or []
            if g:
                graders_by_case[(e['case'], 'base')] = bool(all(x.get('passed') for x in g))
                graders_by_case[(e['case'], 'candidate')] = e.get('verdict') not in ('win', 'loss')
    for f in glob.glob('trials/%s/*.json' % tid):
        name = f.replace('\\', '/').split('/')[-1]
        if not name.endswith('.base.json'):
            continue
        case = name[:-len('.base.json')]
        try:
            leg = json.load(open(f, encoding='utf-8-sig'))
        except Exception:
            continue
        if not isinstance(leg, dict) or 'task.json' not in (leg.get('files') or {}):
            continue
        s = elc.score(f)
        passed = graders_by_case.get((case, 'base'))
        cells.append((s['rule_reproduces_all_train'], s['test_match'], passed))

usable = [c for c in cells if c[0] and c[1] is not None and c[2] is not None]
buckets = Counter()
for _, tm, passed in usable:
    buckets[(passed, round(tm, 1))] += 1
print('legs total', len(cells), 'usable', len(usable))
print('pass-rate by test_match bucket:')
keys = sorted({b for _, b in buckets})
for k in keys:
    p = buckets[(True, k)]
    f = buckets[(False, k)]
    print('  %.1f pass=%d fail=%d' % (k, p, f))
means_pass = [tm for _, tm, p in usable if p]
means_fail = [tm for _, tm, p in usable if not p]
def m(x):
    return round(sum(x) / len(x), 4) if x else None
print('mean test_match pass=%s (n=%d) fail=%s (n=%d)' % (m(means_pass), len(means_pass), m(means_fail), len(means_fail)))