import json,pathlib
F=pathlib.Path('trials/07df8b7f065f5433fbc2d041')
for p in sorted(F.glob('*.base.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    print('#####',p.name,'steps',d.get('steps'),'finish',d.get('finish'),'tok',d['usage']['completion_tokens'],'reasoning',d['usage']['completion_tokens_details']['reasoning_tokens'])
    print('content:',str(d.get('content'))[:900])
    print('files:',list((d.get('files') or {}).keys()))
    for k,v in (d.get('files') or {}).items():
        print('--- %s (%d chars)'%(k,len(v))); print(v[:700])
    print('grader/verify:',json.dumps({k:v for k,v in d.items() if 'grad' in k.lower() or 'verif' in k.lower()})[:600])
