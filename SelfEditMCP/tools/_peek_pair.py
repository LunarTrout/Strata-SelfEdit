import json,pathlib
F=pathlib.Path('trials/2f416d92647512600f5627fc')
print(sorted(p.name for p in F.glob('*')))
for n in ('probe-0.base.json','probe-1.base.json'):
    d=json.loads((F/n).read_text(encoding='utf-8-sig'))
    u=d.get('usage',{})
    print(n,'tokens',u.get('completion_tokens'),'reasoning',(u.get('completion_tokens_details') or {}).get('reasoning_tokens'),'finish',d.get('finish'),'steps',d.get('steps'))
    ev=d.get('events') or []
    print('  events:',len(ev))
    for e in ev[:6]:
        a=e.get('action',{}); print('   step',e.get('step'),a.get('tool'),str(a.get('args'))[:160])
