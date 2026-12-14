import json, glob, os
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        ap = pr.get('adapter_proof')
        ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
        if ad.startswith('694d4c6e') or ad.startswith('c50c90fe'):
            print(os.path.basename(os.path.dirname(str(p)))[:8], pr.get('case'), str(pr.get('verdict')).lower(), ad[:10])