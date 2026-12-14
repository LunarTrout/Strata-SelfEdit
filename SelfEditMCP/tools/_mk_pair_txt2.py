import json,pathlib
sub=json.loads(pathlib.Path('trials/2f416d92647512600f5627fc.json').read_text(encoding='utf-8-sig'))
for g in sub['bundle']['groups']:
    for c in g['cases']:
        if c['id'] not in ('probe-0','probe-1'): continue
        inp=c['input']; msgs=inp.get('resume_messages') or []
        txt=[]
        for m in msgs:
            ct=m.get('content')
            if isinstance(ct,list): ct=' '.join(str(x.get('text','')) for x in ct if isinstance(x,dict))
            txt.append('['+str(m.get('role'))+'] '+str(ct))
        p=pathlib.Path('trials/logic-fork/pair_%s.txt'%('fail' if c['id']=='probe-0' else 'pass'))
        p.write_text('\n'.join(txt),encoding='utf-8')
        print(c['id'],'msgs',len(msgs),'chars',sum(len(t) for t in txt),'files',list((inp.get('files') or {}).keys()),'-> ',p)
        print('   first 300:',txt[1][:300] if len(txt)>1 else txt[:1])
