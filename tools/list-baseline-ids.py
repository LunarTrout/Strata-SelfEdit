import glob, json

out = []
for p in glob.glob('trials/*.json'):
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        continue
    if isinstance(d, dict):
        tid = d.get('trial_id') or d.get('id')
        kind = d.get('kind') or d.get('mode')
        if tid and 'baseline' in str(kind):
            out.append(tid)
print(len(out))
print(' '.join(sorted(set(out))))