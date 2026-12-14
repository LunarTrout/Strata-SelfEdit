"""Intervention test on held-out records, including repeated source IDs."""
import sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from tools import adapter_builder as b
import evolution
rng=np.random.default_rng(42)
bank=[dict(source_id=t,trial_id=str(i),source=(rng.normal(size=30),rng.normal(size=4)),
           donor=(rng.normal(size=30),rng.normal(size=4)),protected=(rng.normal(size=30),rng.normal(size=4)))
      for i,t in enumerate('aabcd')]
original=evolution.factors
seen=[]
def fit(sub,*args,**kw):
    assert 'a' not in {d['source_id'] for d in sub} if len(seen)<4 else True
    result=original(sub,*args,**kw)
    seen.append((kw,result))
    return result
def run():
    seen.clear()
    with patch.object(evolution,'snapshot',lambda d,role,label:d[role]),patch.object(evolution,'factors',fit):
        rec=b.measure(bank,23)
        out=b.fold_scores(bank,rec,23,2,0.1,'ridge',7)
        assert out['folds']==4 and len(seen)==16
        assert all('target_order' in item[0] for item in seen[1:4])
        l,r=seen[0][1]
        x,y=bank[0]['protected']
        assert np.isclose(out['fold_details'][0]['protected'],np.linalg.norm((l.T@r)@x)/np.linalg.norm(y))
        return [np.concatenate([l.ravel(),r.ravel()]) for _,(l,r) in seen[:4]]
before=run()
for d in bank[:2]:
    d['donor'][1][:]+=4
after=run()
assert np.allclose(before,after)
print("PASS task exclusion, shuffled refits, independent protected outputs, rank two")
