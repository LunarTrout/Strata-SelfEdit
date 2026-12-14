import json,pathlib
F=pathlib.Path('trials/1849b8709b63c6245ec742d2')
rows=[]
for p in sorted(F.glob('*.json')):
    if p.name in ('result.json','state.json','pairs.partial.json'): continue
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    files=d.get('files') or {}
    row={'leg':p.name,'steps':d['steps'],'finish':d['finish'],'tokens':d['usage']['completion_tokens'],
         'reasoning':d['usage']['completion_tokens_details']['reasoning_tokens'],
         'harness':[k for k in files if not k.endswith('.png')],
         'tail':' | '.join(str(d.get('content')).splitlines()[-2:])[:180]}
    rows.append(row); print(row)
pathlib.Path('trials/logic-fork/traj320_legs_1849b870.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
