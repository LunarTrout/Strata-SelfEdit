import itertools,pathlib
ref={}
exec(pathlib.Path('tools/arbiter320.py').read_text(encoding='utf-8').split('REFERENCE = ')[1].split("'''")[1].rstrip("'\n\""),ref) if False else None
src=pathlib.Path('tools/arbiter320.py').read_text(encoding='utf-8')
block=src.split("REFERENCE = '''")[1].split("'''")[0]
ns={}; exec(block,ns); move=ns['move']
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
bad=0;n=0
for line in itertools.product([0,2,4,8],repeat=4):
    board=[list(line[i:]+line[:i]) for i in range(4)]
    for d in ('left','right','up','down'):
        b2=list(map(list,zip(*board))) if d in ('up','down') else board
        n+=1
        if move(b2,d)[0]!=oracle(board,d)[0]: bad+=1
print('cases',n,'mismatches',bad)
