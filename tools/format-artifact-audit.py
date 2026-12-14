import json, glob, re
from collections import Counter

suites = {}
for f in sorted(glob.glob('bench/*.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('target') is not None:
            suites.setdefault(c['id'], str(c['target']))


def norm(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


def last_line(text):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    return lines[-1] if lines else ''


cnt = Counter()
examples = {}
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    for e in (d.get('pairs') or d.get('baseline') or []):
        if not isinstance(e, dict):
            continue
        verdict = str(e.get('verdict', '?')).lower()
        case = e.get('case')
        gold = suites.get(case)
        if gold is None or verdict in ('pass', 'win'):
            continue
        for side in ('base', 'candidate'):
            content = (e.get(side) or {}).get('content') or ''
            if len(content) < 50:
                continue
            ll = norm(last_line(content))
            ng = norm(gold)
            if not ng:
                continue
            if ll == ng:
                cnt['final_line_exact_but_verdict_fail'] += 1
                examples.setdefault('fle', (case, verdict, side))
            elif ng in ll:
                cnt['gold_inside_final_line'] += 1
                examples.setdefault('gifl', (case, verdict, side))
            elif ng in norm(content):
                cnt['gold_only_in_body'] += 1
                examples.setdefault('gib', (case, verdict, side))
            else:
                cnt['gold_absent'] += 1

print(cnt.most_common())
print(examples)