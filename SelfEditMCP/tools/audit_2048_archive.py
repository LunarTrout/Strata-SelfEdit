"""Offline audit of four reviewed artifacts; no model invocation."""
import itertools,json,hashlib
from pathlib import Path
folder=Path(__file__).resolve().parents[1]/'trials/54d10c9be7b75f051af0d0f3'
def oracle(board,d):
    result=[[0]*4 for _ in range(4)]
    score=0
    for i in range(4):
        coords=[(i,j) if d in ('left','right') else (j,i) for j in range(4)]
        if d in ('right','down'):coords.reverse()
        vals=[board[y][x] for y,x in coords if board[y][x]]
        for y,x in coords:
            if not vals:break
            v=vals.pop(0)
            if vals and vals[0]==v:
                v+=vals.pop(0)
                score+=v
            result[y][x]=v
    return result,score
def audit(path):
    raw=json.loads(path.read_text())['files']['move.py']
    assert hashlib.sha256(raw.encode()).hexdigest() in reviewed
    scope={'__builtins__':dict(range=range,enumerate=enumerate,len=len,ValueError=ValueError)}
    exec(raw,scope)
    n=bad=0
    for line in itertools.product([0,2,4,8,16,128],repeat=4):
        for d in ('left','right','up','down'):
            board=[list(line[i:]+line[:i]) for i in range(4)]
            if d in ('up','down'):board=list(map(list,zip(*board)))
            inp=[r[:] for r in board]
            out=scope['move'](inp,d)
            n+=1
            if out!=oracle(board,d) or inp!=board or out[0] is inp:bad+=1
    print(path.name,n,bad)
reviewed=['070ddb5937d1e7c571d17be7a6baa37d3664e24d14035922bad29d9cafc0752e', '800d6c3e34cef5798720ce14cd047dacebd5c9f13f8bfd2503460762b99b7726', '5c4964b3b9aac342886a0ee08046167d1088f52b0ac0146a0ea3e2fe812d9669', '056162a149f7762201f9c2e76240c70985c3000c7756d5e3dca6da95f7940152']
for p in folder.glob('regression-*.json'):audit(p)
