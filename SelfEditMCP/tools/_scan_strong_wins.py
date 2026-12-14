"""Find adapters with wins across MANY distinct cases (strong consistent signal above noise)."""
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
        if v == 'win':
            by.setdefault(ad, set()).add(pr.get('case'))
strong = [(ad, len(cs)) for ad, cs in by.items() if len(cs) >= 3]
print('adapters with wins on >=3 distinct cases:', len(strong))
for ad, n in sorted(strong, key=lambda x: -x[1])[:8]:
    print(str(ad)[:14], 'cases', n)