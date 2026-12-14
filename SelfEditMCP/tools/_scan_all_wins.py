import json, glob, os
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        v = str(pr.get('verdict')).lower()
        if v == 'win':
            ap = pr.get('adapter_proof')
            ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
            print(os.path.basename(os.path.dirname(str(p)))[:8], pr.get('case'), 'win', ad[:10])