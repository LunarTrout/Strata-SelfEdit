"""Verify actual matrix displacement, inputs and four-arm contrasts."""
from step_signal import *
from step_causal import evaluate,gap
def check(folder):
    scores={name:np.zeros((2,2)) for name in ('base','positive','negative','random','sham','rollback')}
    hashes={}
    pids=set()
    y,sy,n,sn=labels()
    errors=[]
    for rep in range(2):
        for i,side in enumerate(('good','bad')):
            job=json.loads((folder/f'{side}-{rep}.job').read_text())
            f=Path(job['result_path'])
            r=json.loads(f.read_text())
            pids.add(r['engine_pid'])
            if hashes.setdefault(side,r['prompt_sha256'])!=r['prompt_sha256']:
                raise ValueError('Changed input')
            if set(scores)!={c['case'] for c in r['cases']} or len(r['cases'])!=6:
                raise ValueError('Incomplete run')
            for j,c in enumerate(r['cases']):
                arm=c['case']
                fz=f.parent/f'{j:02}-{arm}.logits'
                if hashlib.sha256(fz.read_bytes()).hexdigest()!=c['logits_sha256']:
                    raise ValueError('Wrong logits')
                scores[arm][rep,i]=gap(np.fromfile(fz,'<f4'),[y,sy],[n,sn])
                if arm in ('positive','negative','random'):
                    proposal=json.loads((folder/f'{arm}-{rep}.json').read_text())
                    x,b=pt.snapshot(str(f.parent/(arm+'.site.before.f32')),'fp16')
                    actual=np.fromfile(f.parent/(arm+'.site.after.f32'),'<f4')-b
                    pred=np.asarray(x)@np.asarray(proposal['rights']).T@np.asarray(proposal['lefts'])
                    error=float(np.linalg.norm(actual-pred)/max(np.linalg.norm(pred),1e-12))
                    if not np.isfinite(error) or error>1e-4:raise ValueError('Factor mismatch')
                    errors.append(error)
    if len(pids)!=1 or None in pids:raise ValueError('Changed runtime')
    data=dict(base=scores['base'],rollback=scores['rollback'],plus=scores['positive'],minus=scores['negative'],sham=scores['random'])
    noise=np.ptp(np.stack([scores[k] for k in ('base','rollback','sham')]).reshape(-1,2),axis=0)
    return dict(scores={k:v.tolist() for k,v in scores.items()},physical_checks=len(errors),max_relative_error=max(errors),
        control_range=noise.tolist(),**evaluate(data,noise))
if __name__=='__main__':
    folder=D/sys.argv[1]
    result=check(folder)
    (folder/'report.json').write_text(json.dumps(result,indent=2))
    print(result)
