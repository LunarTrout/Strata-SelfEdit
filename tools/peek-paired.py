import json, glob

for f in glob.glob('trials/*/result.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    pairs = d.get('pairs') or []
    for e in pairs:
        if isinstance(e, dict) and 'candidate' in e:
            print(json.dumps({k: (list(v.keys()) if isinstance(v, dict) else v) for k, v in e.items()}, indent=1)[:1500])
            raise SystemExit