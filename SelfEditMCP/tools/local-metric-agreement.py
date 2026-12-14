"""Does the verifier-derived local metric move with the grader verdict across archived legs?"""
import glob
import importlib.util
import json
import os
from collections import Counter

spec = importlib.util.spec_from_file_location('elc', 'tools/episode-local-criterion.py')
elc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elc)

pairs = Counter()
per_trial = Counter()
n = 0
for base in sorted(glob.glob('trials/*/*.base.json')):
    cand = base[:-len('.base.json')] + '.candidate.json'
    if not os.path.exists(cand):
        continue
    try:
        b = elc.score(base)
        c = elc.score(cand)
    except Exception:
        continue
    if b.get('train_fit') != 1.0 or c.get('train_fit') != 1.0:
        continue
    if b.get('test_match') is None or c.get('test_match') is None:
        continue
    n += 1
    pairs[(b['test_match'] > c['test_match'], b['test_match'] == c['test_match'])] += 1
    tid = base.split(os.sep)[1]
    cnt = per_trial.setdefault(tid, Counter())
    cnt['n'] += 1
    if b['test_match'] > c['test_match']:
        cnt['lower'] += 1
    elif b['test_match'] < c['test_match']:
        cnt['higher'] += 1
    else:
        cnt['equal'] += 1
print('usable pairs (both train_fit 1.0):', n)
print('per-trial asymmetry:')
for tid, cnt in sorted(per_trial.items(), key=lambda kv: -kv[1]['n']):
    if cnt['n']:
        print('  %s n=%d lower=%d higher=%d equal=%d' % (tid, cnt['n'], cnt['lower'], cnt['higher'], cnt['equal']))
for k, v in sorted(pairs.items(), key=lambda kv: -kv[1]):
    print('candidate_lower=%s equal=%s count=%d' % (k[0], k[1], v))