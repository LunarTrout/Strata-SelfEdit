import json, glob, os
res = {}
for p in glob.glob('trials/*/result.json'):
    try:
        r = json.load(open(p))
    except Exception:
        continue
    for pr in r.get('pairs', []):
        if '2048' in pr.get('case', ''):
            ad = (pr.get('adapter_proof') or {}).get('candidate', ['off'])[0][:8]
            res.setdefault(pr.get('case'), []).append((str(pr.get('verdict')).lower(), os.path.basename(os.path.dirname(str(p)))[:8], ad))
for c, v in sorted(res.items()):
    wins = [x for x in v if x[0] == 'win']
    print(c, 'n=', len(v), 'wins=', len(wins))
    for x in v[:6]:
        print('   ', x)