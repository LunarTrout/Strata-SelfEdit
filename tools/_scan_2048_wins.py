import json, glob, os
wins = {}
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        if '2048' not in pr.get('case', ''):
            continue
        v = str(pr.get('verdict')).lower()
        ad = (pr.get('adapter_proof') or {}).get('candidate', ['off'])[0]
        if v == 'win':
            wins.setdefault(ad, []).append((pr.get('case'), os.path.basename(os.path.dirname(str(p)))[:8]))
for ad, lst in sorted(wins.items(), key=lambda x: -len(x[1])):
    print(ad[:16], 'wins=', len(lst), lst[:3])