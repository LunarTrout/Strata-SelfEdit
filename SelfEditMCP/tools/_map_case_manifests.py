import json, glob
# maps: case -> list of (manifest, has_capture)
case_manifests = {}
for p in glob.glob('trials/manifests/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    for g in d.get('groups', []):
        for c in g.get('cases', []):
            cap = isinstance(c.get('input'), dict) and c['input'].get('capture_checkpoints')
            case_manifests.setdefault(c.get('id'), []).append((p.split('\\')[-1], bool(cap)))
for cid in ('retained', 'transition-a', 'transition-b'):
    print(cid, case_manifests.get(cid, [])[:4])