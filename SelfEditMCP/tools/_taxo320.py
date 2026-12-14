import ast,itertools,json,pathlib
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
def lit(node):
    try: return ast.literal_eval(node)
    except Exception: return None
pairs=[]; stats={'total':0,'board_ok':0,'score_ok':0,'mass_violation':0,'layout_only':0}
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
            except SyntaxError: stats['total']+=1; pairs.append({'trial':tid[:8],'leg':p.name,'syntax_error':True}); continue
            # names bound to board literals
            consts={}
            for n in ast.walk(tree):
                if isinstance(n,ast.Assign) and isinstance(n.value,(ast.List,ast.Tuple)):
                    v=lit(n.value)
                    for t in n.targets:
                        if isinstance(t,ast.Name): consts[t.id]=v
            for n in ast.walk(tree):
                if not isinstance(n,ast.Call) or getattr(n.func,'id',None)!='move' or len(n.args)<2: continue
                b=lit(n.args[0]); dd=lit(n.args[1])
                if b is None or dd not in ('left','right','up','down'):
                    if isinstance(b,ast.Name) and b.id in consts: b=consts[b.id]
                if b is None: continue
                if not (isinstance(b,list) and len(b)==4 and all(isinstance(r,list) and len(r)==4 for r in b)):
                    continue
                stats['total']+=1
                want,score_want=oracle(b,dd)
                # find asserted literal: look at enclosing Compare via parent map
                pairs.append({'trial':tid[:8],'leg':p.name,'board':b,'dir':dd,'oracle_board':want,'oracle_score':score_want})
out=pathlib.Path('trials/logic-fork/traj320_gold_pairs.json')
out.write_text(json.dumps({'stats':stats,'pairs':pairs},ensure_ascii=False,indent=1),encoding='utf-8')
print('move() calls captured:',len(pairs),'unique boards:',len({(json.dumps(x['board']),x['dir']) for x in pairs}))
for x in pairs[:12]: print(x['trial'],x['leg'][:20],x['dir'],'oracle_score',x['oracle_score'])
