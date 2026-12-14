import json, os, glob

for tid in sorted(glob.glob('trials/*/transition-a.base.json'))[-3:]:
    d = json.load(open(tid, encoding='utf-8'))
    files = d.get('files') or {}
    rule = [str(v)[:120] for k, v in files.items() if 'notes' in str(k)]
    print(os.path.basename(os.path.dirname(tid)), '|', rule)
    cand = tid.replace('.base.json', '.candidate.json')
    if os.path.exists(cand):
        dc = json.load(open(cand, encoding='utf-8'))
        rc = [str(v)[:120] for k, v in (dc.get('files') or {}).items() if 'notes' in str(k)]
        print('  candidate |', rc)