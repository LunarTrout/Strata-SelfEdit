"""What actually differs between a failing and a passing leg on the SAME case?

Only confirmed pairs (one leg passes, the other fails) carry evidence about the behaviour we want.
We measure: token cost, boxed presence, whether gold appears, and positional agreement of the two
outputs.  This is the raw material for designing an intervention instead of guessing a layer/dose.
"""
import json, glob, re
from collections import Counter, defaultdict

suites = {}
for f in glob.glob('bench/*.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('target') is not None:
            suites.setdefault(c['id'], str(c['target']))

n = lambda s: re.sub(r'[^a-z0-9]+', '', s.lower())
stats = Counter()
by_case = defaultdict(list)
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or []):
        if not isinstance(e, dict):
            continue
        verdict = str(e.get('verdict', '?')).lower()
        base, cand = e.get('base') or {}, e.get('candidate') or {}
        bg = [g.get('passed') for g in (e.get('base_graders') or [])]
        cg = [g.get('passed') for g in (e.get('candidate_graders') or [])]
        if not bg or not cg:
            continue
        gold = n(suites.get(e['case'], ''))
        for side_name, leg, passed in (('base', base, all(bg)), ('cand', cand, all(cg))):
            content = leg.get('content') or ''
            boxed = re.findall(r'boxed\{([^}]*)\}', content)
            tok = (leg.get('usage') or {}).get('completion_tokens')
            stats[(side_name, 'pass' if passed else 'fail')] += 1
            stats[(side_name, 'pass_boxed' if passed and any(n(x) == gold for x in boxed) else 'pass_nobox')] += 1
        if verdict in ('win', 'loss'):
            by_case[e['case']].append((verdict, (base.get('usage') or {}).get('completion_tokens'),
                                       (cand.get('usage') or {}).get('completion_tokens')))

print(stats.most_common())
print('cases with confirmed win/loss pairs:', len(by_case))
for case, rows in list(by_case.items())[:10]:
    print(case, rows[:4])