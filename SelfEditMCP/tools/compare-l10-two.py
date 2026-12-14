import json, glob, os

for tid in ('9805cd0d90b3e956e2da8612', 'adb7c29101678d0fc184bbd4'):
    for p in glob.glob('trials/%s/cases/*/result.json' % tid):
        res = json.load(open(p, encoding='utf-8'))
        if not isinstance(res, dict) or 'cells' not in res:
            continue
        cells = sorted(c for c, v in res['cells'].items() if v.get('passed') and not str(v.get('expected', '')).startswith('{\"cell\":'))
        print(tid[:8], os.path.basename(os.path.dirname(p)), 'pass cells', len(cells), cells)