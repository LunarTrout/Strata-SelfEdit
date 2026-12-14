import json,pathlib
d=json.loads(pathlib.Path('trials/54d10c9be7b75f051af0d0f3/regression-2048-move-ws.confirm_base.json').read_text(encoding='utf-8-sig'))
n=0
for m in d['trajectory']['messages']:
    if m.get('role')!='assistant': continue
    c=m.get('content')
    if isinstance(c,list): c=' '.join(str(x.get('text','')) for x in c if isinstance(x,dict))
    try: obj=json.loads(c)
    except Exception: continue
    a=obj.get('args',{})
    if obj.get('tool')=='write_file' and a.get('path')=='check.py':
        n+=1
        if n<=2:
            print('===== version',n,'=====')
            print(a['content'])
    if obj.get('tool')=='write_file' and a.get('path')=='move.py':
        print('===== move.py write len',len(a.get('content','')))
print('final move.py ==?')
print(d['files']['move.py'][:400])
