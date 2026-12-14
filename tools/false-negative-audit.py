import json, glob, os, re

suites = {}
for f in glob.glob('bench/*.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    cases = d.get('cases') if isinstance(d, dict) else d
    for case in (cases or []):
        if not isinstance(case, dict):
            continue
        cid = case.get('id')
        gold = case.get('answer') or case.get('expected') or case.get('target')
        if cid and gold is not None:
            suites.setdefault(cid, []).append(str(gold))

print('cases with gold:', len(suites))

def norm(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())

hits = misses = 0
examples = []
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
        golds = suites.get(case)
        if not golds or verdict in ('pass', 'win'):
            continue
        for side in ('base', 'candidate'):
            L = e.get(side) or {}
            content = (L.get('content') or '')
            if len(content) < 50:
                continue
            nc = norm(content)
            found = any(norm(g) and norm(g) in nc for g in golds)
            if found:
                hits += 1
                if len(examples) < 6:
                    examples.append((os.path.basename(os.path.dirname(f))[:10], case, side, verdict))
            else:
                misses += 1
print('legs where gold appears in content:', hits, 'not found:', misses)
for e in examples:
    print(e)