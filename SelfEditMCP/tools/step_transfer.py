"""Frozen method comparison. Dev-only feasibility check; NEVER an adapter acceptance."""
from step_signal import observations, vectors, D, np, pairs, json
from step_lab import collect
import hashlib

LAYERS=(19,23,27,31,35,39)
def get(split,count):
    records={g['good'][0]:g for g in observations(split)}
    return [records[r['index']] for r in [r for r in pairs() if r['split']==split][:count]]

def run():
    # Fit on 16 problems. Standardize on the training set exclusively.
    # A thin dual ridge classifier assigns opposite scores to the sibling steps.
    train=get('fit',16)
    test=get('validation',16)[4:]
    assert len(set(g['good'][0] for g in train+test))==28
    X=[]
    for l in LAYERS:
        x=vectors(train+test,l,0)
        x=x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
        centered=x-x[:len(train)].mean((0,1,2))
        X.append(centered/np.sqrt((centered[:len(train)]**2).sum(-1).mean()))
    x=np.concatenate(X,axis=-1)
    t=x[:len(train)].mean(2).reshape(len(train)*2,-1)
    gram=t@t.T
    weights=np.linalg.solve(gram+np.eye(len(gram))*np.trace(gram)/len(gram),np.tile([1.,-1.],len(train)))@t
    pred=x[len(train):]@weights
    gap=pred[:,0].mean(1)-pred[:,1].mean(1)
    noise=np.abs(pred[:,:,0]-pred[:,:,1]).max(1)
    ok=int(sum(gap>noise))
    reverse=int(sum(gap< -noise))
    passed=bool(ok>=10 and reverse<=1)
    if passed:
        np.savez(D/'readout-dev.npz',direction=weights)
    return dict(validation=[g['good'][0] for g in test],fit=[g['good'][0] for g in train],
                gaps=gap.tolist(),repeat_range=noise.tolist(),positive=ok,reverse=reverse,
                advance_to_intervention_only=passed,scope="pre-action input readout; no causal claim")
if __name__=='__main__':
    import sys
    if '--collect' in sys.argv:
        collect(16,'fit')
        collect(16,'validation')
    path=D/'transfer.json'
    result=run()
    result['script_sha256']=hashlib.sha256(open(__file__,'rb').read()).hexdigest()
    path.write_text(json.dumps(result,indent=2,allow_nan=False))
    print(result)
