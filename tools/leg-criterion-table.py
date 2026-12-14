"""Per-leg table: local verifier-derived criterion vs grader verdict on one archived trial.

Agreement is the reproducibility check for the local metric; disagreement means the metric is not a
predictor of the episode outcome and must be fixed before any intervention is measured.
"""
import glob, importlib.util, json, sys
from collections import Counter

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)


def main(tid):
    d = json.load(open('trials/%s/result.json' % tid, encoding='utf-8-sig'))
    verdicts = {}
    for e in (d.get('baseline') or []) + (d.get('pairs') or []):
        if isinstance(e, dict) and 'case' in e:
            graders = e.get('base_graders') or e.get('graders') or []
            if graders:
                verdicts[e['case']] = bool(all(g.get('passed') for g in graders))
    rows = Counter()
    for f in sorted(glob.glob('trials/%s/*.json' % tid)):
        try:
            leg = json.load(open(f, encoding='utf-8-sig'))
        except Exception:
            continue
        if not isinstance(leg, dict) or 'task.json' not in (leg.get('files') or {}):
            continue
        case = f.split('\\')[-1].rsplit('.', 1)[0]
        case = case.rsplit('.base', 1)[0].rsplit('.candidate', 1)[0]
        s = elc.score(f)
        v = verdicts.get(case)
        rows[(v, s['rule_reproduces_all_train'], s['test_match'])] += 1
        print(case, 'verdict=', v, 'train_fit=', s['train_fit'], 'test_match=', s['test_match'])
    print('summary:', dict(rows))


if __name__ == '__main__':
    main(sys.argv[1])