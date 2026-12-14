import json, glob
rows = []
for f in glob.glob('adapters/*.json'):
    d = json.loads(open(f, encoding='utf-8-sig').read())
    comps = d.get('components') or []
    layers = [c.get('layer') for c in comps] if isinstance(comps, list) else []
    if 31 in layers:
        rows.append((len(comps), len(layers and [l for l in layers if l == 31]), f[-24:-5], layers, d.get('hypothesis', '')[:60]))
for r in sorted(rows):
    print(r)
print('total', len(rows))