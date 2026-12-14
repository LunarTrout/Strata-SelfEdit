import difflib,json,pathlib
REF=pathlib.Path('tools/arbiter320.py').read_text(encoding='utf-8').split("REFERENCE = '''")[1].split("'''")[0]
ns={}; exec(REF,ns); ref_move=ns['move']
PAIRS=[('88f390f0c81e344bec5891f8','obs-gold-first'),('10706d2698203148c7da09b0','ctl-sham-note')]
def last_write(tid,case,side):
    d=json.loads((pathlib.Path('trials')/tid/(case+'.'+side+'.json')).read_text(encoding='utf-8-sig'))
    src=None
    for m in d['trajectory']['messages']:
        if m.get('role')!='assistant': continue
        c=m.get('content')
        if isinstance(c,list): c=' '.join(str(x.get('text','')) for x in c if isinstance(x,dict))
        try: o=json.loads(c)
        except Exception: continue
        a=o.get('args',{})
        if o.get('tool')=='write_file' and a.get('path') in ('check.py','check_move.py'): src=a['content']
    return d,src
for tid,case in PAIRS:
    db,sc_=last_write(tid,case,'base'); dc,sc2=last_write(tid,case,'candidate')
    print('=====',tid[:8],case,'| base tok',db['usage']['completion_tokens'],'cand tok',dc['usage']['completion_tokens'])
    A=(sc_ or '').splitlines(); B=(sc2 or '').splitlines()
    first=None
    for i,(x,y) in enumerate(zip(A,B)):
        if x.strip()!=y.strip(): first=i; break
    if first is None: first=min(len(A),len(B))
    print(' first differing line index',first,'of',len(A),len(B))
    for j in range(max(0,first-2),min(first+3,max(len(A),len(B)))):
        a=A[j].strip() if j<len(A) else '<none>'
        b=B[j].strip() if j<len(B) else '<none>'
        print('  L%-3d base: %s'%(j+1,a[:110]))
        print('        cand: %s'%(b[:110]))
