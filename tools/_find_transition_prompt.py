import json, glob
for p in glob.glob('trials/manifests/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    for g in d.get('groups', []):
        for c in g.get('cases', []):
            if c.get('id') == 'transition-a':
                inp = c.get('input')
                print(p.split('\\')[-1], 'input keys', list(inp.keys()) if isinstance(inp, dict) else type(inp))
                raise SystemExit