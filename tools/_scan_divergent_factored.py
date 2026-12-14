import json, glob, os
# factored adapters with BOTH win and loss/both_failed on same case (true divergence), no harm-block concern
div = {}
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        ap = pr.get('adapter_proof')
        ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
        v = str(pr.get('verdict')).lower()
        div.setdefault(ad, {}).setdefault(pr.get('case'), set()).add(v)
factored = set()
for p in glob.glob('adapters/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    if d.get('format', '').endswith('factored.v1'):
        factored.add(os.path.basename(p)[:-5])
for ad, cases in div.items():
    if ad not in factored:
        continue
    for cid, vs in cases.items():
        if 'win' in vs and ('loss' in vs or 'both_failed' in vs):
            print('DIVERGENT', ad[:14], cid, sorted(vs))