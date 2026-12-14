import json, glob, os
targets = ('f087c64d', 'bfd06ef5', '231ebf13')
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        ap = pr.get('adapter_proof')
        ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
        if ad.startswith(targets):
            print(os.path.basename(os.path.dirname(str(p)))[:8], pr.get('case'), str(pr.get('verdict')).lower(), ad[:8])