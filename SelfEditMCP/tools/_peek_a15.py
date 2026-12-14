import json,pathlib
F=pathlib.Path('trials/a15c54ec9c7c0b31554fff04')
for p in sorted(F.glob('*.json')):
    if p.name in ('result.json','state.json','pairs.partial.json'): continue
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    print(p.name,'steps',d['steps'],'finish',d['finish'],'tokens',d['usage']['completion_tokens'],'reasoning',d['usage']['completion_tokens_details']['reasoning_tokens'])
    print('   ',' | '.join(str(d.get('content')).splitlines()[-2:])[:160])
