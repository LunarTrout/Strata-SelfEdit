import json,pathlib,subprocess,sys,tempfile
TR=pathlib.Path('trials/54d10c9be7b75f051af0d0f3')
SAMPLE=[[2,2,4,4],[0,2,0,2],[4,4,8,0],[2,0,2,0]]
def oracle_move(board,d):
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
REF="def move(board,direction):\n    b=[r[:] for r in board]\n    return oracle_move(b,direction)\n"
def ref_src():
    return ("def oracle_move(board,direction):\n"
            "    res=[[0]*4 for _ in range(4)]; score=0\n"
            "    for i in range(4):\n"
            "        coords=[(i,j) if direction in ('left','right') else (j,i) for j in range(4)]\n"
            "        if direction in ('right','down'): coords.reverse()\n"
            "        vals=[board[y][x] for y,x in coords if board[y][x]]\n"
            "        for y,x in coords:\n"
            "            if not vals: break\n"
            "            v=vals.pop(0)\n"
            "            if vals and vals[0]==v:\n"
            "                v+=vals.pop(0); score+=v\n"
            "            res[y][x]=v\n"
            "    return res,score\nmove=oracle_move\n")
rows=[]
for p in sorted(TR.glob('regression-*.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    mv=d['files']['move.py']
    for m in d['trajectory']['messages']:
        if m.get('role')!='assistant': continue
        c=m.get('content')
        if isinstance(c,list): c=' '.join(str(x.get('text','')) for x in c if isinstance(x,dict))
        try: obj=json.loads(c)
        except Exception: continue
        a=obj.get('args',{})
        if obj.get('tool')=='write_file' and a.get('path')=='check.py':
            src=a.get('content','')
            r={}
            with tempfile.TemporaryDirectory() as td:
                tdp=pathlib.Path(td)
                (tdp/'move.py').write_text(src=mv and mv,encoding='utf-8') if False else (tdp/'move.py').write_text(mv,encoding='utf-8')
                (tdp/'check.py').write_text(src,encoding='utf-8')
                r['real']=subprocess.run([sys.executable,'check.py'],cwd=td,capture_output=True,text=True).returncode
                (tdp/'move.py').write_text(ref_src(),encoding='utf-8')
                r['ref']=subprocess.run([sys.executable,'check.py'],cwd=td,capture_output=True,text=True).returncode
            rows.append({'leg':p.name.replace('regression-2048-move-ws.','').replace('.json',''),'chars':len(src),
                         'exit_with_real_move':r['real'],'gold_ok_vs_reference': r['ref']==0})
for i,r in enumerate(rows): print(i+1,r)
out=pathlib.Path('trials/logic-fork/traj320_gold_audit.json')
out.write_text(json.dumps({'criterion':'check.py version passes when the leg move.py is replaced by an independent reference implementation (gold correctness decoupled from code correctness)','sample':SAMPLE,'rows':rows},ensure_ascii=False,indent=1),encoding='utf-8')
print('wrote',out, len(rows),'rows')
