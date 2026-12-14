import json,pathlib
f=pathlib.Path('trials/54d10c9be7b75f051af0d0f3')
for p in sorted(f.glob('regression-*.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    print('==',p.name,'top keys:',list(d.keys()))
    for k,v in d.items():
        if isinstance(v,dict):
            print('  ',k,'dict keys:',list(v.keys())[:12])
        elif isinstance(v,list):
            print('  ',k,'list len',len(v))
        else:
            s=str(v); print('  ',k,'=',s[:120])
