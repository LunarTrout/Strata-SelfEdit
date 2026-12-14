"""Offline: lineage, rank ceiling, negative evidence and idempotence."""
from pathlib import Path
import tempfile,sys
from unittest.mock import patch,Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import evolution as e
import numpy as np
def rejected(task):
    try: task()
    except ValueError:return
    raise AssertionError('unsafe operation accepted')
def record(a,gene,outcome='local_only'):
    return dict(adapter=a,genes=gene,outcome=outcome)
def test():
    slot=dict(rank=2,input_dim=4,output_dim=3,kind='qsa')
    p=Mock()
    p.pack_factored_adapter.return_value={'adapter_id':'new'}
    p.submit_trial.return_value={'trial_id':'id','status':'queued'}
    leader=dict(adapter_id='leader')
    p.load.return_value=dict(components=[])
    with tempfile.TemporaryDirectory(dir=e.ROOT) as folder,patch.object(e,'STORE',Path(folder)),patch.object(e,'live',return_value=(leader,p,{'1':slot,'2':slot})),patch.object(e,'calibration',return_value=({},'hash')):
        def gene(k,n=1):return e.freeze(k,np.ones((n,3)),np.ones((n,4)),slot)
        a,b=record('a',{'1':gene(1)}),record('b',{'2':gene(2)})
        assert e.eligible([a,b,record('bad',a['genes'],'harm')])==[b]
        rejected(lambda:gene(1,3))
        with patch.object(e,'history',return_value=[a,b]):
            child=dict(operator='combine',seed=1,hypothesis='test',prediction='test',edits=[])
            child['from']=['a','b']
            plan=dict(question='q',falsifier='f',calibration='id',children=[child])
            e.spawn(plan,True)
            assert not p.submit_trial.called and not p.pack_factored_adapter.called
            e.spawn(plan);e.spawn(plan)
            assert p.submit_trial.call_count==1 and p.submit_trial.call_args.kwargs['parent_id']=='leader'
            assert len(p.pack_factored_adapter.call_args.args[0])==2
            child['from']=['unknown'];rejected(lambda:e.spawn(plan))
            child['from']=['a'];child['edits']=[dict(layer=1,proposal=gene(1,2),extend=True)]
            rejected(lambda:e.spawn(plan))
            child['edits']=[dict(layer=1,proposal=gene(1),extend=True)]
            p.load.return_value=dict(components=[dict(layer=1,rank=1)])
            rejected(lambda:e.spawn(plan))
    print('PASS preview, crossover, idempotency, harm exclusion, ancestry and aggregate rank')
if __name__=='__main__':test()
