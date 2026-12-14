"""Audit nominal local matrix response. No calls to a serving engine."""
import json,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import evolution as e
import numpy as np

def factor(c,side,dim):
    h=c[side+'_sha256']
    raw=(ROOT/'adapters/factors'/(h+'.f32')).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=h: raise ValueError('bad factor digest')
    a=np.frombuffer(raw,'<f4').reshape(c['rank'],c[dim]).astype(float)
    if not np.isfinite(a).all(): raise ValueError('nonfinite factor')
    return a

def audit(aid,tids):
    leader=e.g.load(ROOT/'leader.json')
    a=e.g.load(ROOT/'adapters'/(aid+'.json'))
    if a['model']!=leader['trunk'] or a.get('parent') or a.get('rank1_base') or len(a['components'])!=1 or leader['adapter_id']:
        raise ValueError('Only single-site bare-parent edits can be replayed independently here')
    c=a['components'][0]
    L=factor(c,'left','output_dim')
    R=factor(c,'right','input_dim')
    label='L'+str(c['layer'])
    rows=[]
    for d in e.get_bank(tids,leader):
        x,b=e.snapshot(d,'source',label)
        _,v=e.snapshot(d,'donor',label)
        y=v.astype(float)-b.astype(float)
        delta=(x.astype(float)@R.T)@L
        np.testing.assert_allclose(delta,sum((x@r)*l for l,r in zip(L,R)),rtol=1e-8,atol=1e-10)
        rows.append(dict(trial=d['trial_id'],change=float(np.linalg.norm(delta)),gap=float(np.linalg.norm(y)),
                         signed_alignment=float(delta@y/(np.linalg.norm(y)*np.linalg.norm(delta))) if np.linalg.norm(delta)*np.linalg.norm(y)>0 else None))
    return dict(adapter=aid,rank=c['rank'],norm=float(np.sqrt(((L@L.T)*(R@R.T)).sum())),rows=rows,
                ratio=sum(t['change'] for t in rows)/sum(t['gap'] for t in rows))

if __name__=='__main__':
    print(json.dumps(audit(sys.argv[1],sys.argv[2].split(',')),indent=2,allow_nan=False))
