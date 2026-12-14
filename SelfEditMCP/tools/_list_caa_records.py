import json, glob
for p in glob.glob('activations/*.json'):
    try:
        d = json.load(open(p))
    except Exception:
        continue
    lab = d.get('label', '')
    if 'fail' in lab or 'pass' in lab or 'ws' in lab or 'wol' in lab:
        print(p.split('\\')[-1].replace('.json',''), '|', lab, '| norm', round(d.get('norm', 0), 3), '| layer', d.get('layer'))