import json, glob, os

rows = []
for f in glob.glob('trials/*/result.json'):
    tid = os.path.basename(os.path.dirname(f))
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    legs = []
    if isinstance(d.get('pairs'), list):
        for pair in d['pairs']:
            for side in ('base', 'candidate'):
                L = pair.get(side) or {}
                if L.get('usage') and L.get('content'):
                    legs.append((len(L['content']), L['usage'].get('completion_tokens')))
    elif isinstance(d.get('baseline'), list):
        for b in d['baseline']:
            for side in ('base', 'candidate'):
                L = b.get(side) or {}
                if L.get('usage') and L.get('content'):
                    legs.append((len(L['content']), L['usage'].get('completion_tokens')))
    if len(legs) >= 2:
        cs = [c for c, _ in legs]
        rows.append((tid, len(cs), min(cs), max(cs), max(cs) / max(1, min(cs))))

rows.sort(key=lambda r: -r[4])
print('candidates with length spread >= 3x:', sum(1 for r in rows if r[4] >= 3))
for r in rows[:15]:
    print(r[0], 'legs=%d' % r[1], 'min=%d' % r[2], 'max=%d' % r[3], 'ratio=%.1f' % r[4])