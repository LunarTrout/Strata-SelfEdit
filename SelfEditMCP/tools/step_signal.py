"""Cross-task forecast on steps; validation data never enters the fit."""
from step_lab import *
from functools import lru_cache
@lru_cache(maxsize=1)
def labels():
    tok=load_tokenizer(PACK)
    ids=[tok.encode(t) for t in ("Yes"," Yes","No"," No")]
    assert all(len(x)==1 for x in ids)
    return [x[0] for x in ids]
def observations(split):
    groups={}
    for f in D.glob('*-*.json'):
        job=json.loads(f.read_text())
        if job.get('split')!=split:continue
        p=Path(job['result_path'])
        if not p.exists():continue
        data=json.loads(p.read_text())
        if [x['case'] for x in data['cases']]!=['base','sham','rollback']:raise ValueError('incomplete')
        if job['leader']!=json.loads((ROOT/'leader.json').read_text()):raise ValueError('stale leader')
        values=[]
        for i,arm in enumerate(('base','sham','rollback')):
            logits=np.fromfile(p.parent/f'{i:02}-{arm}.logits','<f4').astype(float)
            if not np.isfinite(logits).all():raise ValueError('bad logits')
            y,sy,n,sn=labels()
            values.append(float(np.logaddexp(logits[y],logits[sy])-np.logaddexp(logits[n],logits[sn])))
        groups.setdefault(job['key'],{})[job['side']]=(job['index'],values,p.parent)
    return [v for v in groups.values() if len(v)==2]

def vectors(groups,l,which):
    return np.asarray([[[pt.snapshot(str(g[side][2]/f'{arm}.L{l}.before.f32'),'fp16')[which]
                        for arm in ['base','rollback']] for side in ['good','bad']] for g in groups],float)
def summarize():
    groups=observations('fit')
    if len(groups)<3:raise ValueError('need 3 independent pairs')
    out=dict(steps=[dict(index=g['good'][0],good=g['good'][1],bad=g['bad'][1]) for g in groups],layers={})
    for l in [19,23,27,31,35,39]:
        x=vectors(groups,l,0)
        diff=x[:,0].mean(1)-x[:,1].mean(1)
        gate=diff.sum(0)-diff
        scores=np.einsum('nk,nsrk->nsr',gate,x)
        gap=scores[:,0].mean(1)-scores[:,1].mean(1)
        noise=np.abs(scores[:,:,0]-scores[:,:,1]).max(1)
        out['layers'][l]=dict(input_repeat_relative=float(np.median(np.linalg.norm(x[:,:,0]-x[:,:,1],axis=-1)/np.linalg.norm(x[:,:,0],axis=-1))),
                            held_task_gap=gap.tolist(),repeat_range=noise.tolist(),
                            positive_above_range=int(np.sum(gap>noise)),negative_below_range=int(np.sum(gap< -noise)))
    return out
if __name__=='__main__':print(json.dumps(summarize(),indent=2,allow_nan=False))
