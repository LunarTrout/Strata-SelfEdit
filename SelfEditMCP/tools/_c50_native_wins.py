import json, glob, os
# find trials where c50c90fe won, list case + bundle to identify native winning manifests
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        ap = pr.get('adapter_proof')
        ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
        if ad.startswith('c50c90fe') and str(pr.get('verdict')).lower() == 'win':
            print(os.path.basename(os.path.dirname(str(p)))[:8], pr.get('case'))