import ast,json,pathlib
REF=pathlib.Path('tools/arbiter320.py').read_text(encoding='utf-8').split("REFERENCE = '''")[1].split("'''")[0]
ns={}; exec(REF,ns); ref_move=ns['move']
def lit(n):
    try: return ast.literal_eval(n)
    except Exception: return None
PAIRS=[('88f390f0c81e344bec5891f8','obs-gold-first'),('10706d2698203148c7da09b0','ctl-sham-note')]
def ops(tid,case,side):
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
    tree=ast.parse(src); consts={}
    for n in ast.walk(tree):
        if isinstance(n,ast.Assign) and isinstance(n.value,(ast.List,ast.Tuple)):
            v=lit(n.value)
            for t in n.targets:
                if isinstance(t,ast.Name): consts[t.id]=v
    parent={}
    for n in ast.walk(tree):
        for ch in ast.iter_child_nodes(n): parent[ch]=n
    out=[]
    for n in ast.walk(tree):
        if not isinstance(n,ast.Call) or getattr(n.func,'id',None)!='move' or len(n.args)<2: continue
        b=lit(n.args[0]); dd=lit(n.args[1])
        if b is None and isinstance(n.args[0],ast.Name): b=consts.get(n.args[0].id)
        if dd not in ('left','right','up','down'): continue
        cur,exp=n,None
        while cur in parent:
            cur=parent[cur]
            if isinstance(cur,ast.Compare):
                for s in [cur.left]+list(cur.comparators):
                    v=lit(s)
                    if not isinstance(v,(list,tuple)) or not v: continue
                    cand=[list(r) for r in v] if len(v)==4 and all(isinstance(r,(list,tuple)) and len(r)==4 for r in v) else None
                    if cand is None and len(v)==2 and isinstance(v[0],(list,tuple)) and len(v[0])==4: cand=[list(r) for r in v[0]]
                    if cand: exp=cand; break
                if exp: break
        valid=None
        if isinstance(b,list) and len(b)==4 and all(isinstance(r,list) and len(r)==4 for r in b) and exp:
            valid = (ref_move([r[:] for r in b],dd)[0]==exp)
        out.append({'board':b,'dir':dd,'expected':exp,'valid_vs_reference':valid})
    return out
for tid,case in PAIRS:
    A=ops(tid,case,'base'); B=ops(tid,case,'candidate')
    print('=====',tid[:8],case,'base ops',len(A),'cand ops',len(B))
    n=max(len(A),len(B)); first=None
    for i in range(n):
        a=A[i] if i<len(A) else None; b=B[i] if i<len(B) else None
        ka=(json.dumps(a['board']),a['dir'],json.dumps(a['expected'])) if a else None
        kb=(json.dumps(b['board']),b['dir'],json.dumps(b['expected'])) if b else None
        if ka!=kb: first=i; break
    print(' first semantic divergence at op index',first)
    for i in range(max(0,(first or 0)-1),min(n,(first or 0)+2)):
        a=A[i] if i<len(A) else None; b=B[i] if i<len(B) else None
        def fmt(x):
            if not x: return '<none>'
            return 'dir=%s board=%s valid=%s'%(x['dir'],json.dumps(x['board'])[:70],x['valid_vs_reference'])
        print('  op%-2d base  %s'%(i,fmt(a)))
        print('        cand  %s'%fmt(b))
    va=sum(1 for x in A if x['valid_vs_reference']); vb=sum(1 for x in B if x['valid_vs_reference'])
    print('  valid-vs-reference: base %d/%d, cand %d/%d'%(va,len(A),vb,len(B)))
