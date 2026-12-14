import json, glob
for p in glob.glob('adapters/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    if 'unit_direction' in d:
        u = d['unit_direction']
        print(p.split('\\')[-1][:12], 'type', type(u).__name__, 'len', len(u))
        if isinstance(u, list) and u:
            print('elem0', str(u[0])[:60])
        break