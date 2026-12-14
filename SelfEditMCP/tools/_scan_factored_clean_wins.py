import json, glob, os
# collect factored adapters with wins; check their harm status indirectly by prior both_failed/loss usage
wins = {}
harm_used = set()
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        ap = pr.get('adapter_proof')
        ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
        v = str(pr.get('verdict')).lower()
        if v == 'win':
            wins.setdefault(ad, []).append(pr.get('case'))
        if v in ('loss', 'both_failed'):
            harm_used.add(ad)
# factored adapters on disk
factored = set()
for p in glob.glob('adapters/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    if d.get('format', '').endswith('factored.v1'):
        factored.add(os.path.basename(p)[:-5])
print('factored adapters:', len(factored))
for ad, cases in sorted(wins.items(), key=lambda x: -len(x[1])):
    if ad in factored and ad not in harm_used:
        print('CANDIDATE', ad[:12], 'wins', len(cases), cases[:4])