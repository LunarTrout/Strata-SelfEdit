import json,pathlib
d=json.loads(pathlib.Path('trials/manifests/bbeh-paired-regressions.json').read_text(encoding='utf-8-sig'))
for g in d['groups']:
    print('defaults:',json.dumps(g.get('defaults'))[:300])
    for c in g['cases']:
        print(' ',c['id'],'graders',json.dumps(c.get('graders')),'driver',(c.get('driver') or {}).get('id'),'oracle keys',list((c.get('oracle') or {}).keys()))
