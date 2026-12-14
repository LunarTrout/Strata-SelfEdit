import json,pathlib
out={}
for name,tag in (('probe-0.base.json','fail'),('probe-1.base.json','pass')):
    d=json.loads((pathlib.Path('trials/2f416d92647512600f5627fc')/name).read_text(encoding='utf-8-sig'))
    tr=d.get('trajectory') or {}
    msgs=tr.get('messages') or []
    txt=[]
    for m in msgs:
        c=m.get('content')
        if isinstance(c,list): c=' '.join(str(x.get('text','')) for x in c if isinstance(x,dict))
        txt.append(('['+str(m.get('role'))+'] '+str(c)))
    p=pathlib.Path('trials/logic-fork/pair_%s.txt'%tag); p.write_text('\n'.join(txt),encoding='utf-8')
    out[tag]={'path':str(p),'chars':sum(len(t) for t in txt),'messages':len(msgs)}
print(json.dumps(out))
