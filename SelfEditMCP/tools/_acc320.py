import ast,json,pathlib,collections
REF_SRC=pathlib.Path('tools/arbiter320.py').read_text(encoding='utf-8').split("REFERENCE = '''")[1].split("'''")[0]
ns={}; exec(REF_SRC,ns); ref_move=ns['move']
def lit(n):
    try: return ast.literal_eval(n)
    except Exception: return None
F=pathlib.Path('trials/aa28e3d985a3c25bc2b5cb80')
rows=[]
for p in sorted(list(F.glob('*.base.json'))+list(F.glob('*.candidate.json'))):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    per={'leg':p.name,'steps':d['steps'],'finish':d['finish'],'tokens':d['usage']['completion_tokens'],
         'reasoning':d['usage']['completion_tokens_details']['reasoning_tokens'],'resolved':0,'correct':0}
    for m in d['trajectory']['messages']:
        if m.get('role')!='assistant': continue
        c=m.get('content')
        if isinstance(c,list): c=' '.join(str(x.get('text','')) for x in c if isinstance(x,dict))
        try: obj=json.loads(c)
        except Exception: continue
        a=obj.get('args',{})
        if obj.get('tool')!='write_file' or a.get('path') not in ('check.py','check_move.py'): continue
        src=a.get('content','')
        try: tree=ast.parse(src)
        except SyntaxError: per['syntax_error']=True; continue
        consts={}
        for n in ast.walk(tree):
            if isinstance(n,ast.Assign) and isinstance(n.value,(ast.List,ast.Tuple)):
                v=lit(n.value)
                for t in n.targets:
                    if isinstance(t,ast.Name): consts[t.id]=v
        parent={}
        for n in ast.walk(tree):
            for ch in ast.iter_child_nodes(n): parent[ch]=n
        seen=set()
        for n in ast.walk(tree):
            if not isinstance(n,ast.Call) or getattr(n.func,'id',None)!='move' or len(n.args)<2: continue
            b=lit(n.args[0]); dd=lit(n.args[1])
            if b is None and isinstance(n.args[0],ast.Name): b=consts.get(n.args[0].id)
            if dd not in ('left','right','up','down'): continue
            if not (isinstance(b,list) and len(b)==4 and all(isinstance(r,list) and len(r)==4 for r in b)): continue
            cur,exp=n,None
            while cur in parent:
                cur=parent[cur]
                if isinstance(cur,ast.Compare):
                    for side in [cur.left]+list(cur.comparators):
                        v=lit(side)
                        if not isinstance(v,(list,tuple)) or not v: continue
                        cand = [list(r) for r in v] if len(v)==4 and all(isinstance(r,(list,tuple)) and len(r)==4 for r in v) else None
                        if cand is None and len(v)==2 and isinstance(v[0],(list,tuple)) and len(v[0])==4: cand=[list(r) for r in v[0]]
                        if cand: exp=cand; break
                    if exp: break
            if exp is None: continue
            key=(json.dumps(b),dd,json.dumps(exp))
            if key in seen: continue
            seen.add(key); per['resolved']+=1
            if ref_move([r[:] for r in b],dd)[0]==exp: per['correct']+=1
    rows.append(per)
    print(per)
pathlib.Path('trials/logic-fork/traj320_arbiter_aa28e3d9.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
for r in rows:
    if r['resolved']: print(r['leg'], 'accuracy %.2f'%(r['correct']/r['resolved']), f"({r['correct']}/{r['resolved']})")
