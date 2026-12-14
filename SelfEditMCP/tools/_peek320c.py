import json,pathlib
F=pathlib.Path('trials/4781d603f1e6e243dccb3e93')
rows=[]
for p in sorted(list(F.glob('*.base.json'))+list(F.glob('*.candidate.json'))):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    rows.append({'leg':p.name,'steps':d['steps'],'finish':d['finish'],'tok':d['usage']['completion_tokens'],
                 'reasoning':d['usage']['completion_tokens_details']['reasoning_tokens'],
                 'tail':' | '.join(str(d.get('content')).splitlines()[-2:])[:160]})
    print(rows[-1]['leg'],'steps',rows[-1]['steps'],'finish',rows[-1]['finish'],'tok',rows[-1]['tok'],'reasoning',rows[-1]['reasoning'])
    print('    ',rows[-1]['tail'])
pathlib.Path('trials/logic-fork/traj320_legs_4781d603.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
