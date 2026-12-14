import json,pathlib,collections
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
def tr(b): return [list(r) for r in zip(*b)]
pairs=json.loads(pathlib.Path('trials/logic-fork/traj320_gold_pairs.json').read_text(encoding='utf-8'))['pairs']
# reuse taxonomy examples (wrong ones) — recompute from pairs+expected is not stored, so redo minimal scan via stored examples file
ex=json.loads(pathlib.Path('trials/logic-fork/traj320_gold_taxonomy.json').read_text(encoding='utf-8'))['examples']
cnt=collections.Counter()
for e in ex:
    def as_board(x):
        if isinstance(x,list): return x
        try: return json.loads(x)
        except Exception: return eval(x)
    try:
        b=as_board(e[2]); d=e[3]; exp=as_board(e[4])
        if not (isinstance(b,list) and len(b)==4 and all(isinstance(r,list) and len(r)==4 for r in b)
                and isinstance(exp,list) and len(exp)==4):
            cnt[('malformed',)]+=1; continue
        ob,_=oracle(b,d)
    except Exception:
        cnt[('malformed',)]+=1; continue
    tags=[]
    try:
        for dd in ('left','right','up','down'):
            if oracle(b,dd)[0]==exp: tags.append('other_direction:'+dd)
        if tr(oracle(b,d)[0])==exp: tags.append('transpose_of_output')
        if oracle(tr(b),d)[0]==exp: tags.append('transpose_of_input')
    except Exception as exc:
        tags.append('check_failed:' + type(exc).__name__ + ':' + str(exc)[:60])
    cnt[tuple(tags) or ('unexplained',)]+=1
print(json.dumps({str(k):v for k,v in cnt.items()},indent=1))
pathlib.Path('trials/logic-fork/traj320_layout_hypothesis.json').write_text(json.dumps({'counts':{str(k):v for k,v in cnt.items()},'examples':[list(e) for e in ex]},indent=1,default=str),encoding='utf-8')
