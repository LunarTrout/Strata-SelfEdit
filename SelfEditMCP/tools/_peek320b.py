import json,pathlib
F=pathlib.Path('trials/10706d2698203148c7da09b0')
rows=[]
for p in sorted(list(F.glob('*.base.json'))+list(F.glob('*.candidate.json'))):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    files=d.get('files') or {}
    rows.append({'leg':p.name,'steps':d['steps'],'finish':d['finish'],'tok':d['usage']['completion_tokens'],
                 'reasoning':d['usage']['completion_tokens_details']['reasoning_tokens'],
                 'harness':[k for k in files if k!='move.py'],
                 'tail':' | '.join(str(d.get('content')).splitlines()[-2:])[:150]})
    print(rows[-1]['leg'],'steps',rows[-1]['steps'],'finish',rows[-1]['finish'],'tok',rows[-1]['tok'],'reason',rows[-1]['reasoning'],rows[-1]['harness'])
    print('   ',rows[-1]['tail'])
pathlib.Path('trials/logic-fork/traj320_legs_10706d26.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
print('wrote legs json; tokens_spent 45849 > token_budget 40000 yet partial=false')
