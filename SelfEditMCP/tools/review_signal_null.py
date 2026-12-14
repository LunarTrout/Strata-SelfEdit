"""Descriptive audit only. Assumes paired sign exchangeability for the null comparison."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np,evolution as e
ids='2f416d92647512600f5627fc,9f82bc6462b1e604278c1570,b25a78ad19dfe4624258359e,b8f61c4d1e2a3b0601cfe7c2,ba4d46180b868e4ccce81719'.split(',')
bank=e.get_bank(ids,e.g.load(Path('leader.json')))
def cos(a,b):
 return (a*b).sum(-1)/np.maximum(np.linalg.norm(a,axis=-1)*np.linalg.norm(b,axis=-1),1e-30)
rows=[]
for n in range(40):
 l='L'+str(n)
 if not all(l in r['branches'][k]['files'] for r in bank for k in ['source','donor']):continue
 a,b=[np.array([e.snapshot(r,k,l)[1] for r in bank],float) for k in ['source','donor']]
 y=b-a
 if not np.linalg.norm(y):continue
 rows.append(y@y.T)
import itertools
def scores(g):
 z=g.sum(1)-g.diagonal()
 return (z/np.sqrt(g.diagonal()*(g.sum()-2*z-g.diagonal()))).mean()
s=np.array([[scores(g*np.outer(h,h)) for g in rows] for h in itertools.product([1,-1],repeat=5)])

assert len(rows)==40
null=s.max(1)
result=dict(trial_ids=ids,layers=len(rows),observed=s[0].tolist(),best=float(null[0]),argmax=int(s[0].argmax()),null_maxima=null.tolist(),at_least_as_high=int(sum(null>=null[0]-1e-10)), assignments=len(null),sham=[])
for d in bank:
 for role,b in d['branches'].items():
    p=Path(b['files']['L23']).parent
    a,x,z=[np.fromfile(p/(name+'.logits'),dtype='<f4') for name in ['00-base','01-sham','02-rollback']]
    assert a.size==248320 and np.isfinite([a,x,z]).all()
    result['sham'].append(dict(trial=d['trial_id'],role=role,position=b['position'],tops=[int(t.argmax()) for t in (a,x,z)],max_diff=float(abs(a-z).max())))
print(json.dumps(result,indent=2))
