import json,pathlib
d=json.loads(pathlib.Path('trials/manifests/replay-4967816e6e5a3103b8a1310a.json').read_text(encoding='utf-8-sig'))
print('promotion',d.get('promotion'),'budget',d.get('budget'),'max_tokens',d.get('max_tokens'),'effort',d.get('reasoning_effort'))
for g in d['groups']:
    for c in g['cases']:
        print(c['id'],'| held_out',c.get('held_out'),'| regression',c.get('regression'),'| graders',[x['id'] for x in c.get('graders',[])],'| oracle keys',list((c.get('oracle') or {}).keys()),'| step_tokens',(c.get('input') or {}).get('step_tokens'),'| max_steps',(c.get('input') or {}).get('max_steps'),'| resume_msgs',len((c.get('input') or {}).get('resume_messages') or []),'| files',list(((c.get('input') or {}).get('files') or {}).keys()))
