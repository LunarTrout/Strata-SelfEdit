"""Cross-fit a residual step ranker from frozen hot captures. No editor edits."""
from step_signal import *
LAYERS=(19,23,27,31,35,39)
def features(groups):
    raw=np.array([[g[s][1] for s in ('good','bad')] for g in groups])
    a=raw[:,0]-raw[:,1]
    result={}
    for l in LAYERS:
        for index in (0,1):
            x=vectors(groups,l,index).mean(2)
            result[f'L{l}-{index}']=x[:,0]-x[:,1]
    return a,result
def learn(x,a):
    # A ranker on differences is antisymmetric on exchange of the two branches.
    # Predict the error of the original preference, not the task answer.
    scale=max(np.median(abs(a)),1e-8)
    y=scale-a
    gram=x@x.T
    penalty=np.trace(gram)/len(x)
    w=x.T@np.linalg.solve(gram+np.eye(len(x))*penalty,y)
    return w
def fit(groups):
    raw,features_by_layer=features(groups)
    base=raw.mean(1)
    predictions=[]
    for name,x in features_by_layer.items():
        oof=np.array([v@learn(np.delete(x,j,0),np.delete(base,j)) for j,v in enumerate(x)])
        predictions.append(oof)
    delta=np.mean(predictions,axis=0)
    # Choose update by held-task signed accuracy with a penalty for breaking correct decisions.
    def utility(k):
        good=base+k*delta>0
        return int(good.sum()-((base>0)&~good).sum())
    k=max((0,.25,.5,1,2),key=utility)
    return dict(gain=k,train=len(groups),crossfit=[utility(j) for j in (0,.25,.5,1,2)]),{n:k*learn(x,base)/len(predictions) for n,x in features_by_layer.items()}
def score(group,weights):
    raw,fx=features(group)
    base=raw.mean(1)
    corrected=base+sum(x@weights[n] for n,x in fx.items())
    return dict(n=len(group),bare=int((base>0).sum()),ranked=int((corrected>0).sum()),repairs=int(((base<=0)&(corrected>0)).sum()),regressions=int(((base>0)&(corrected<=0)).sum()))
if __name__=='__main__':
    train=observations('fit')
    valid=observations('validation')
    assert not {g['good'][0] for g in train}&{g['good'][0] for g in valid}
    history=[]
    for n in (8,12,16,len(train)):
        pool=sorted(train,key=lambda g:g['good'][0])
        info,w=fit(pool[:n])
        if n<len(train):info['next']=score(pool[n:n+4],w)
        history.append(info)
    np.savez(D/'residual-fit.npz',**w)
    report=dict(history=history,validation=score(valid,w),scope='offline relative preference only, never promotion')
    print(report)
    (D/'residual-report.json').write_text(json.dumps(report,indent=2))
