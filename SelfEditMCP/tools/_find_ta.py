import json,pathlib
for p in sorted(pathlib.Path('trials/manifests').glob('*.json')):
    try: d=json.loads(p.read_text(encoding='utf-8-sig'))
    except Exception: continue
    for g in d.get('groups',[]):
        ids=[c.get('id') for c in g.get('cases',[])]
        if 'transition-a' in ids:
            c=[x for x in g['cases'] if x['id']=='transition-a'][0]
            print(p.name,'| driver',(c.get('driver') or {}).get('id'),'| max_tokens',c.get('max_tokens'),'| graders',[x['id'] for x in c.get('graders',[])],'| oracle_keys',list((c.get('oracle') or {}).keys()),'| input_keys',list((c.get('input') or {}).keys()))
            break
