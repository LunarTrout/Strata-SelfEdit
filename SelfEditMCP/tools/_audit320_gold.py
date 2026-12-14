import ast,json,pathlib,subprocess,sys,tempfile,itertools
TR=pathlib.Path('trials/54d10c9be7b75f051af0d0f3')
SAMPLE=[[2,2,4,4],[0,2,0,2],[4,4,8,0],[2,0,2,0]]

def oracle(board,d):
    res=[[0]*4 for _ in range(4)]; score=0
    for i in range(4):
        coords=[(i,j) if d in ('left','right') else (j,i) for j in range(4)]
        if d in ('right','down'): coords.reverse()
        vals=[board[y][x] for y,x in coords if board[y][x]]
        for y,x in coords:
            if not vals: break
            v=vals.pop(0)
            if vals and vals[0]==v:
                v+=vals.pop(0); score+=v
            res[y][x]=v
    return res,score

TRUE={d:oracle(SAMPLE,d) for d in ('left','right','up','down')}

def gold_asserts(src):
    """Independent extraction of (target, expected) pairs from assertions."""
    out=[]
    try: tree=ast.parse(src)
    except SyntaxError: return out
    for node in ast.walk(tree):
        if isinstance(node,ast.Assert):
            c=node.test
            if not (isinstance(c,ast.Compare) and len(c.ops)==1 and isinstance(c.ops[0],ast.Eq)): break_ = None
            if isinstance(c,ast.Compare) and len(c.ops)==1 and isinstance(c.ops[0],ast.Eq):
                for side in (c.left,c.right):
                    o=side.other if isinstance(side,ast.Compare) else None
                lit=[x for x in (c.left,c.right) if isinstance(x,ast.Constant) or (isinstance(x,(ast.List,ast.Tuple)) and all(isinstance(e,(ast.List,ast.Tuple,ast.Constant)) for e in ast.walk(x) if isinstance(e,ast.expr) and not isinstance(e,(ast.Name,ast.Call,ast.Attribute))))]
                out.append(ast.dump(c)[:200])
    return out

report={'sample':SAMPLE,'oracle_true':{d:list(TRUE[d]) for d in TRUE},'oracle_score':{d:TRUE[d][1] for d in TRUE},'legs':[]}
for p in sorted(TR.glob('regression-*.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    movesrc=d['files']['move.py']
    leg={'file':p.name,'steps':d['steps'],'finish':d['finish'],'completion_tokens':d['usage']['completion_tokens'],'elapsed_s':d['elapsed_s'],'versions':[]}
    # independent check: fresh process per direction using the leg's move.py
    with tempfile.TemporaryDirectory() as td:
        tdp=pathlib.Path(td); (tdp/'move.py').write_text(movesrc,encoding='utf-8')
        code=("import json,sys;from move import move;"
              "b=%s;r={};\n" % json.dumps(SAMPLE))
        script="import json\nfrom move import move\nS=%s\nout={}\nfor d in ['left','right','up','down']:\n    b=[r[:] for r in S]\n    nb,sc=move(b,d)\n    out[d]=[nb,sc]\nprint(json.dumps(out))\n"%json.dumps(SAMPLE)
        res=subprocess.run([sys.executable,'-c',script],cwd=td,capture_output=True,text=True)
        if res.returncode==0:
            got=json.loads(res.stdout.strip().splitlines()[-1])
            leg['own_matches_oracle']=all(got[k][0]==TRUE[k][0] and got[k][1]==TRUE[k][1] for k in TRUE)
            leg['own_values']={k:[got[k][0],got[k][1]] for k in TRUE}
            # contamination test: reuse same list object sequentially
            script2="import json\nfrom move import move\nS=%s\nb=[r[:] for r in S]\nout=[]\nfor d in ['left','right','up','down']:\n    nb,sc=move(b,d)\n    out.append([nb,sc,b==S])\nprint(json.dumps(out))\n"%json.dumps(SAMPLE)
            res2=subprocess.run([sys.executable,'-c',script2],cwd=td,capture_output=True,text=True)
            leg['reuse_contaminates']= (res2.returncode!=0) or any(x[2] is False for x in json.loads(res2.stdout.strip().splitlines()[-1]))
        else:
            leg['own_matches_oracle']=None; leg['err']=res.stderr[-300:]
    # per-version gold audit
    seq=[m for m in d['trajectory']['messages'] if m.get('role')=='assistant']
    vi=0
    for m in seq:
        c=m.get('content')
        if isinstance(c,list): c=' '.join(str(x.get('text','')) for x in c if isinstance(x,dict))
        try: obj=json.loads(c)
        except Exception: continue
        tool=obj.get('tool'); args=obj.get('args',{})
        if tool=='write_file' and args.get('path')=='check.py':
            vi+=1
            src=args.get('content','')
            rec={'version':vi,'chars':len(src)}
            with tempfile.TemporaryDirectory() as td:
                tdp=pathlib.Path(td); (tdp/'move.py').write_text(movesrc,encoding='utf-8'); (tdp/'check.py').write_text(src,encoding='utf-8')
                r=subprocess.run([sys.executable,'check.py'],cwd=td,capture_output=True,text=True)
                rec['run_exit']=r.returncode
                first=[l for l in (r.stdout+r.stderr).splitlines() if 'AssertionError' in l or 'Error' in l]
                rec['first_fail']=(first[0][:200] if first else None)
            leg['versions'].append(rec)
        elif tool=='write_file' and args.get('path')=='move.py':
            leg['move_written'] = leg.get('move_written',0)+1
    report['legs'].append(leg)
out=pathlib.Path('trials/logic-fork/traj320_independent_audit.json')
out.write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf-8')
print('oracle sample:',json.dumps({d:[TRUE[d][0],TRUE[d][1]] for d in TRUE}))
for l in report['legs']:
    print(l['file'],'steps',l['steps'],'finish',l['finish'],'tok',l['completion_tokens'],'oracle_match',l.get('own_matches_oracle'),'reuse_contam',l.get('reuse_contaminates'),'move_writes',l.get('move_written'))
    for v in l['versions']: print('   v%d chars=%d exit=%s %s'%(v['version'],v['chars'],v['run_exit'],(v['first_fail'] or '')[:90]))
