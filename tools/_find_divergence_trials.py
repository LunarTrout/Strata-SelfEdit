import json, glob, os
targets = ('9c2bd762', 'c89b2192')
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        ap = pr.get('adapter_proof')
        ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
        if ad.startswith(targets) and pr.get('case') in ('transition-a', 'web_of_lies-1'):
            print(os.path.basename(os.path.dirname(str(p)))[:8], pr.get('case'), str(pr.get('verdict')).lower(), ad[:10])