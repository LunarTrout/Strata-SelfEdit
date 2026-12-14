import json, glob, os
win_ad = {}
harm = set()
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
            win_ad.setdefault(ad, set()).add(pr.get('case'))
        if v in ('loss', 'both_failed'):
            harm.add(ad)
factored = {}
for p in glob.glob('adapters/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    if d.get('format', '').endswith('factored.v1'):
        factored[os.path.basename(p)[:-5]] = d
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
for ad, cases in win_ad.items():
    if ad in factored and ad not in harm and (cases & cap_cases):
        print('CANDIDATE', ad[:16], 'wins_on_capture', sorted(cases & cap_cases)[:3], 'all_wins', len(cases))