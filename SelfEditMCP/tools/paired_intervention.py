"""Diagnostic only, no binding. Fit input gate and output direction separately."""
from step_signal import *
from step_causal import gap
def fit(groups,layer):
    X=vectors(groups,layer,0).mean(2).reshape(-1,4096)
    Y=vectors(groups,layer,1).mean(2).reshape(-1,2048)
    m=np.array([np.mean(g[k][1]) for g in groups for k in ('good','bad')])
    sign=np.tile([1.,-1.],len(groups))
    gram=X@X.T
    b=X.T@np.linalg.solve(gram+np.eye(len(X))*np.trace(gram)/len(X),sign)
    # Normalize for unit RMS trigger on fit, with zero component on mean state
    mu=X.mean(0)
    b-=mu*(mu@b)/(mu@mu)
    b/=np.sqrt(np.mean((X@b)**2))
    a=(Y-Y.mean(0)).T@(m-m.mean())
    a*=np.median(np.linalg.norm(Y[0::2]-Y[1::2],axis=1))/np.linalg.norm(a)
    return a,b

def experiment(index,layer):
    groups=sorted(observations('fit'),key=lambda g:g['good'][0])
    train=groups[:16]
    assert index not in [g['good'][0] for g in train]
    held=next(g for g in groups if g['good'][0]==index)
    a,b=fit(train,layer)
    path=D/f'paired-{index}-L{layer}'
    path.mkdir(exist_ok=True)
    y,sy,n,sn=labels()
    for rep in range(2):
        random=np.random.default_rng(42+rep).standard_normal(len(a))
        random*=np.linalg.norm(a)/np.linalg.norm(random)
        refs={}
        for arm,left in [('positive',a),('negative',-a),('random',random)]:
            f=path/f'{arm}-{rep}.json'
            raw=json.dumps(dict(lefts=[left.tolist()],rights=[b.tolist()],rank=1,tensor=f'blk.{layer}.attn_output.weight'),allow_nan=False)
            if f.exists() and f.read_text()!=raw:raise RuntimeError('Plan changed')
            f.write_text(raw)
            refs[arm]={'site':dict(kind='rank1',ref=str(f))}
        refs['sham']={'site':dict(kind='self')}
        for side in (['good','bad'] if rep==0 else ['bad','good']):
            src=held[side][2].parent
            ids=list(map(int,(src/'prompt.tokens').read_text().split(',')))
            plan=dict(targets={'site':dict(operation='qsa_output',position=len(ids)-2,layer=layer)},
                      arms=dict(list(refs.items())[::1 if rep==0 else -1]))
            record=path/f'{side}-{rep}.job'
            if not record.exists():
                job=pt.start_circuit_diagnostic('c3b76930ba8983be87fe46a0',ids,plan)
                record.write_text(json.dumps(job))
            job=json.loads(record.read_text())
            result=Path(job['result_path'])
            deadline=time.monotonic()+360
            while not result.exists():
                if time.monotonic()>deadline or 'Traceback' in Path(job['log_path']).read_text(errors='replace'):
                    raise RuntimeError(job['log_path'])
                time.sleep(1)
            out=result.parent
            values={}
            for f in out.glob('*.logits'):
                key=f.stem.split('-',1)[1]
                z=np.fromfile(f,'<f4')
                values[key]=gap(z,[y,sy],[n,sn])
            print(rep,side,values,flush=True)
            (path/f'{side}-{rep}.scores').write_text(json.dumps(values))
if __name__=='__main__':experiment(int(sys.argv[1]),int(sys.argv[2]))
