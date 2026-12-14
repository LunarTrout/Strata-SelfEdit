import ast,itertools,json,pathlib
TR=pathlib.Path('trials/54d10c9be7b75f051af0d0f3')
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
GRID=list(itertools.product([0,2,4,8,16],repeat=4))
rows=[]
for p in sorted(TR.glob('regression-*.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    leg=p.name.replace('regression-2048-move-ws.','').replace('.json','')
    src=d['files']['move.py']
    tree=ast.parse(src)
    funcs=[n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)]
    # self-reference inside move.py?
    rows.append({'leg':leg,'file':'move.py','funcs':funcs,'self_ref':any('ref' in f for f in funcs)})
    for m in d['trajectory']['messages']:
        if m.get('role')!='assistant': continue
        c=m.get('content')
        if isinstance(c,list): c=' '.join(str(x.get('text','')) for x in c if isinstance(x,dict))
        try: obj=json.loads(c)
        except Exception: continue
        a=obj.get('args',{})
        if obj.get('tool')!='write_file' or a.get('path')!='check.py': continue
        cs=a.get('content','')
        try:
            ct=ast.parse(cs)
        except SyntaxError as e:
            rows.append({'leg':leg,'file':'check.py','chars':len(cs),'parse_error':str(e)[:80]})
            continue
        refs=[n for n in ast.walk(ct) if isinstance(n,ast.FunctionDef) and 'ref' in n.name]
        verdict=[]
        for fn in refs:
            seg=ast.get_source_segment(cs,fn)
            scope={}
            try: exec(seg,scope)
            except Exception as e:
                verdict.append({'fn':fn.name,'exec_error':str(e)[:80]}); continue
            line_fn=scope.get('ref_line'); move_fn=scope.get('ref_move')
            bad=badsc=0; n=0
            for line in GRID:
                board=[list(line[i:]+line[:i]) for i in range(4)]
                for dd in ('left','right','up','down'):
                    b2=[r[:] for r in board]
                    if dd in ('up','down'): b2=list(map(list,zip(*b2)))
                    want=oracle(board,dd)
                    try:
                        got=move_fn(b2,dd) if move_fn else (line_fn and None)
                    except Exception:
                        got=None
                    n+=1
                    if got is None or list(got[0])!=want[0]: bad+=1
                    elif got[1]!=want[1]: badsc+=1
            verdict.append({'fn':fn.name,'cases':n,'board_mismatch':bad,'score_only_mismatch':badsc})
        rows.append({'leg':leg,'file':'check.py','chars':len(cs),'self_refs':verdict})
out=pathlib.Path('trials/logic-fork/traj320_selfreference_audit.json')
out.write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
for r in rows:
    if 'self_refs' in r and r['self_refs']: print(r['leg'],'check',r['chars'],r['self_refs'])
    elif 'funcs' in r: print(r['leg'],'move.py funcs',r['funcs'])
print('wrote',out)
