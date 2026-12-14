import sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import evolution as e
from evolution_review import difference
def leg(value):return {'files':{'out':value}}
assert difference(leg('[1]'),leg('[[1]]'))=='missing_singleton_list'
assert difference(leg('[1]'),leg('[[0]]'))=='different_json_unlocalized'
assert difference(leg('[1]'),leg('[1]'))=='unchanged_files'
ops=[dict(layer=i) for i in [3,5]]
p=dict(design='ablation',children=[dict(seed=7,operator='pair',edits=ops)],predictions=dict(A='a',B='b',AB='ab'))
a,b,ab=e.variants(p)
assert a['edits']+b['edits']==ab['edits'] and a['seed']==b['seed']==ab['seed']
assert not e.eligible([dict(outcome='local_only',plan={'scope':'within_source'},genes={})])
def snap(i,k,label):
    return {'source':(np.eye(4)[i],np.zeros(2)),'donor':(np.eye(4)[2],np.eye(2)[i]),'protected':(np.eye(4)[3],np.zeros(2))}[k]
with patch.object(e,'snapshot',snap):
    for method in ('blend','ridge'):
        l,r=e.factors([0,1],3,2,0.2,0,method)
        assert np.allclose((np.eye(4)[2:]@r.T)@l,0)
        assert np.isclose(np.linalg.norm(r.T@l),.2*np.sqrt(2))
print('PASS exact wrapper attribution, paired design, source isolation, guarded factor norms')
