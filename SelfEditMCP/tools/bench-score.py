"""Single score board across all benchmarks we can measure: per-leg pass rate by suite and family,
token cost, and confirmed win/loss.  This is the number the pipeline must raise, not a verdict label.
"""
import json, glob, re
from collections import defaultdict

import unicodedata


def extract_pass(content, gold):
    """Declared extraction grader: boxed match, else last non-empty line (prefix unwrapped)."""
    if not content or gold is None:
        return False
    n = lambda s: re.sub(r'[^a-z0-9]+', '', unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode())
    g = n(gold)
    if not g:
        return False
    for boxed in re.findall(r'boxed\{([^}]*)\}', str(content)):
        if n(boxed) == g:
            return True
    lines = [x.strip() for x in str(content).splitlines() if x.strip()]
    if not lines:
        return False
    last = re.sub(r'(?i)^\W*final\s*answer\s*[:：]\s*', '', lines[-1]).strip().strip('*_`')
    return n(last) == g or g in n(last)


suites = {}
for f in sorted(glob.glob('bench/*.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id'):
            suites.setdefault(c['id'], f.split('\\')[-1].replace('.json', ''))


def suite_of(case):
    if case in suites:
        return suites[case]
    m = re.match(r'([a-z_]+?)-\d+', case)
    return m.group(1) if m else 'other'


legs = defaultdict(lambda: {'n': 0, 'pass': 0, 'extract': 0, 'tokens': 0, 'wall': 0})
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or []):
        if not isinstance(e, dict):
            continue
        s = suite_of(e.get('case', ''))
        for side in ('base', 'candidate'):
            leg = e.get(side) or {}
            graders = e.get(f'{side}_graders') or []
            if not graders:
                continue
            bucket = legs[(s, side)]
            bucket['n'] += 1
            strict = bool(graders) and all(g.get('passed') for g in graders)
            gold = None
            for cf in sorted(glob.glob('bench/*.json')):
                try:
                    cd = json.load(open(cf, encoding='utf-8'))
                except Exception:
                    continue
                clist = cd.get('cases') if isinstance(cd, dict) else cd
                for c in (clist or []):
                    if isinstance(c, dict) and c.get('id') == e.get('case') and c.get('target') is not None:
                        gold = str(c['target'])
                        break
                if gold is not None:
                    break
            bucket['pass'] += int(strict)
            bucket['extract'] += int(extract_pass(leg.get('content'), gold))
            bucket['tokens'] += (leg.get('usage') or {}).get('completion_tokens') or 0
            bucket['wall'] += int(bool(leg.get('budget_wall')))

tot = defaultdict(lambda: [0, 0, 0, 0])
for (s, side), b in legs.items():
    tot[side][0] += b['pass']; tot[side][1] += b['n']; tot[side][2] += b['tokens']; tot[side][3] += b['extract']
for side in ('base', 'candidate'):
    p, n, t = tot[side][:3]
    e = tot[side][3]
    print(f"OVERALL {side}: strict {p}/{n} = {round(100*p/max(n,1),2)}%, extracted {e}/{n} = "
          f"{round(100*e/max(n,1),2)}%, avg tokens {round(t/max(n,1))}")

print('suite | side | legs | pass_rate | avg_tokens | walls')
rows = sorted(legs.items())
for (s, side), b in rows:
    print(f"{s} | {side} | {b['n']} | {b['pass']}/{b['n']} = {round(100*b['pass']/max(b['n'],1),1)}% | "
          f"{round(b['tokens']/max(b['n'],1))} | {b['wall']}")