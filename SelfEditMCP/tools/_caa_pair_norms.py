import json, glob
recs = {}
for p in glob.glob('activations/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    recs.setdefault(d.get('label', ''), []).append((p.split('\\')[-1].replace('.json', ''), round(d.get('norm', 0), 3)))
for lab in ('caa-pass-class', 'caa-fail-class', 'ws1-pos-l23', 'ws1-neg-l23', 'caa-within-sorting-ws0pass-vs-ws1fail'):
    print(lab, recs.get(lab, [])[:4])