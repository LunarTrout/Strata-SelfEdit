import json, glob
for p in glob.glob('trials/manifests/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    ids = [c.get('id', '') for g in d.get('groups', []) for c in g.get('cases', [])]
    if any('linguini' in i for i in ids):
        print(p.split('\\')[-1], ids[:4])
        break