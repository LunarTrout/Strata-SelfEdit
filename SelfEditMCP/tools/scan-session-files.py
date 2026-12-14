import json, glob, os

found = []
for f in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    entries = d.get('pairs') or d.get('baseline') or []
    for e in entries:
        if not isinstance(e, dict):
            continue
        for side in ('base', 'candidate'):
            L = e.get(side) or {}
            s = L.get('pi_session')
            if s and os.path.exists(s):
                found.append((os.path.basename(os.path.dirname(f)), e.get('case'), side, s))
print('sessions present:', len(found))
for r in found[:6]:
    print(r[0][:12], r[1], r[2], os.path.getsize(r[3]))