import json, glob, os
by = {}
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        ap = pr.get('adapter_proof')
        ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
        v = str(pr.get('verdict')).lower()
        if v == 'win' and ad.startswith('c50c90fe'):
            by.setdefault(ad, []).append(pr.get('case'))
for ad, cs in by.items():
    print(ad[:14], 'wins on', len(cs), 'cases:')
    for c in sorted(set(cs)):
        print('   ', c)