import ast,json,pathlib,collections
ids=['07df8b7f065f5433fbc2d041','a41a2d30a4d820fc35fe14a7','88f390f0c81e344bec5891f8','cea7a6de999acd96e5cc9ad0',
     'de79cc9952fbb9468a9d2367','4781d603f1e6e243dccb3e93','10706d2698203148c7da09b0','1b538e5f923e6ef1ec491bf2','2c0d604a82adb9d151c5d099']
def oracle(board,d):
    res=[[0]*4 for _ in range(4)]; score=0
    for i in range(4):
        coords=[(i,j) if d in ('left','right') else (j,i) for j in range(4)]
        if d in ('right','down'): coords.reverse()
        vals=[board[y][x] for y,x in coords if board[y][x]]
        for y,x in coords:
            if not vals: break
            v=vals.pop(0)
            if vals and vals[0]==v: v+=vals.pop(0); score+=v
            res[y][x]=v
    return res,score
def lit(n):
    try: return ast.literal_eval(n)
    except Exception: return None
cls=collections.Counter(); examples=[]
for tid in ids:
    F=pathlib.Path('trials')/tid
    if not F.is_dir(): continue
    for p in sorted(list(F.glob('*.base.json'))+list(F.glob('*.candidate.json'))):
        d=json.loads(p.read_text(encoding='utf-8-sig'))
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
            except SyntaxError: cls['syntax_error_version']+=1; continue
            consts={}
            for n in ast.walk(tree):
                if isinstance(n,ast.Assign) and isinstance(n.value,(ast.List,ast.Tuple)):
                    v=lit(n.value)
                    for t in n.targets:
                        if isinstance(t,ast.Name): consts[t.id]=v
            parent={}
            for n in ast.walk(tree):
                for ch in ast.iter_child_nodes(n): parent[ch]=n
            for n in ast.walk(tree):
                if not isinstance(n,ast.Call) or getattr(n.func,'id',None)!='move' or len(n.args)<2: continue
                b=lit(n.args[0]); dd=lit(n.args[1])
                if b is None and isinstance(n.args[0],ast.Name): b=consts.get(n.args[0].id)
                if not isinstance(b,list) or len(b)!=4 or not all(isinstance(r,list) and len(r)==4 for r in b): continue
                if dd not in ('left','right','up','down'): continue
                # walk up to a Compare and grab literal expectation
                cur=n; exp=None
                while cur in parent:
                    cur=parent[cur]
                    if isinstance(cur,ast.Compare):
                        for side in [cur.left]+list(cur.comparators):
                            inner=side
                            while isinstance(inner,ast.BoolOp): inner=inner.values[0]
                            v=lit(inner)
                            if isinstance(v,(list,tuple)) and v: exp=v; break
                        if exp is not None: break
                if exp is None: cls['no_literal_expectation']+=1; continue
                ob,score_want=oracle(b,dd)
                exp_board = exp[0] if isinstance(exp,(tuple,list)) and len(exp)==2 and isinstance(exp[0],(list,tuple)) else (exp if isinstance(exp,list) else None)
                if exp_board is None: cls['unparsed']+=1; continue
                in_sum=sum(map(sum,b)); out_sum=sum(map(sum,exp_board))
                oracle_sum=sum(map(sum,ob))
                if exp_board==ob:
                    cls['board_matches_oracle']+=1
                    ew = lit([x for x in (ast.Constant(0),)][0]) if False else None
                    sc = exp[1] if isinstance(exp,tuple) and len(exp)==2 else None
                    cls['score_ok' if sc==score_want else 'score_mismatch']+=1
                else:
                    if out_sum!=oracle_sum: cls['mass_violation']+=1; examples.append((tid[:8],p.name,b,dd,exp_board,ob,score_want))
                    else: cls['layout_only']+=1; examples.append((tid[:8],p.name,b,dd,exp_board,ob,score_want))
out=pathlib.Path('trials/logic-fork/traj320_gold_taxonomy.json')
out.write_text(json.dumps({'classes':dict(cls),'examples':examples[:8]},ensure_ascii=False,indent=1,default=str),encoding='utf-8')
print(json.dumps(dict(cls),indent=1))
for e in examples[:4]: print(e[0],e[1][:18],e[3],'expected',e[4],'oracle',e[5])
