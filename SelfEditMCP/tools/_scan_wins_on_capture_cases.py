import json, glob, os
# adapters that won AND appear in capture-enabled case families (probe/2048/transition-workspace)
win_ad = set()
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        if str(pr.get('verdict')).lower() == 'win':
            ap = pr.get('adapter_proof')
            ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
            win_ad.add(ad)
cap_cases = set()
for p in glob.glob('trials/manifests/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    for g in d.get('groups', []):
        for c in g.get('cases', []):
            if isinstance(c.get('input'), dict) and c['input'].get('capture_checkpoints'):
                cap_cases.add(c.get('id'))
print('win adapters:', len(win_ad), 'capture cases:', sorted(cap_cases)[:10])
# which win-adapters also ran on capture cases
hits = {}
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        if pr.get('case') in cap_cases:
            ap = pr.get('adapter_proof')
            ad = (ap.get('candidate', ['off'])[0] if isinstance(ap, dict) else 'off')
            v = str(pr.get('verdict')).lower()
            hits.setdefault(ad, set()).add(v)
for ad, vs in sorted(hits.items(), key=lambda x: -len(x[1])):
    if 'win' in vs:
        print('WIN-on-capture-case', ad[:12], sorted(vs))