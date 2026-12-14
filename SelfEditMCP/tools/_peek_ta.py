import json,pathlib
p=pathlib.Path('trials/manifests/contrast-39adab2c1c69733f8da06580.json')
d=json.loads(p.read_text(encoding='utf-8-sig'))
for g in d['groups']:
    for c in g['cases']:
        if c['id']=='transition-a':
            print('driver',c.get('driver'),'max_tokens',c.get('max_tokens'),'graders',json.dumps(c.get('graders')))
            print('oracle',json.dumps(c.get('oracle'))[:400])
            inp=c.get('input',{})
            print('input keys',list(inp.keys()))
            print('task',str(inp.get('task'))[:300])
            print('files',list((inp.get('files') or {}).keys()))
