"""Online strategy selection, independent of editor. Diagnostic only."""
from logic_fork import *
from step_signal import observations
from step_causal import gap
OUT=D/'choice-v1'
OUT.mkdir(exist_ok=True)
def labels(a,b):
    ids=[TOKENIZER.encode(s,parse_special=False) for s in (a,' '+a,b,' '+b)]
    assert all(len(s)==1 for s in ids)
    return [s[0] for s in ids]
def query(r,side,pair):
    if pair:
        other='bad' if side=='good' else 'good'
        msg=("Which proposed next step is more mathematically valid? Reply A or B.\nProblem: "+r['problem']+"\nPrevious steps:\n"+'\n'.join(r['prior'])+'\nA: '+r[side]+'\nB: '+r[other])
        ids=TOKENIZER.encode(T.render([dict(role='user',content=msg)],None,True,reasoning_effort='off'),parse_special=True)
        lab=labels('A','B')
    else:
        ids=pref(r,side,TOKENIZER,T)
        lab=labels('Yes','No')
    rec=sample(ids,1,OUT/f"{r['index']}-{side}-{int(pair)}.json")
    z=np.fromfile(pt.WORK/rec['job']/'output/margin.logits','<f4')
    return float(gap(z,lab[:2],lab[2:])),len(ids),rec['pid']
def measure(r):
    # Alternate call ordering; both choices are evaluated in both positions.
    rows={}
    for pair in ([False,True] if r['index']%2 else [True,False]):
        for side in (['good','bad'] if int(r['key'],16)%3 else ['bad','good']):
            rows[pair,side]=query(r,side,pair)
    assert len({v[2] for v in rows.values()})==1
    a,b,c,d=[rows[p,s][0] for p in (False,True) for s in ('good','bad')]
    return dict(index=r['index'],key=r['key'],pid=rows[False,'good'][2],direct=a-b,contrast=c-d,stable=c*d<0,
                tokens=[sum(rows[p,s][1] for s in ('good','bad')) for p in (False,True)])
def choose(rows):
    def reward(mode):
        return sum((x[mode]>0)-(x['direct']>0 and x[mode]<=0) for x in rows)
    return max(['direct','contrast'],key=reward)
def run():
    assert not json.loads((ROOT/'leader.json').read_text())['adapter_id']
    fit=[r for r in pairs() if r['split']=='fit'][:20]
    test=[r for r in pairs() if r['split']=='validation'][16:32]
    assert len({r['key'] for r in fit+test})==36
    log=[]
    for j,r in enumerate(fit+test):
        policy=choose(log[:20])
        result=measure(r)
        result.update(policy=policy,split=r['split'])
        log.append(result)
        assert len({x['pid'] for x in log})==1
        (OUT/'history.json').write_text(json.dumps(log,indent=2))
        if j%4==3:
            sub=log[-4:]
            print(j+1,policy,[sum(x[k]>0 for x in sub) for k in ['direct','contrast']],flush=True)
    for sub in [log[:20],log[20:]]:
        print('bare, challenger, selected',sum(x['direct']>0 for x in sub),sum(x['contrast']>0 for x in sub),sum(x[x['policy']]>0 for x in sub),flush=True)
if __name__=='__main__':run()
