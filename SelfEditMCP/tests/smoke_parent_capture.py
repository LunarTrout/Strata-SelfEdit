from pathlib import Path
import tempfile,sys,json
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root.parent/'Strata/runtime/bin/serve')]
import selfedit_hot as hot,evolution as e
def reject(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('unsafe acceptance')
with tempfile.TemporaryDirectory() as tmp:
    r=Path(tmp)
    aid='a'*24
    tid='b'*24
    leader=dict(adapter_id=aid,trial_runtime='runtime',submission_id=tid)
    (r/'leader.json').write_text(json.dumps(leader))
    f=r/'trials'/tid
    f.mkdir(parents=True)
    state=dict(adapter_id=aid,status='passed',published=True)
    (f/'state.json').write_text(json.dumps(state))
    body=dict(mode='capture',capture_parent=aid)
    hot.check_parent(r,body,'runtime')
    reject(lambda:hot.check_parent(r,body,'different'))
    reject(lambda:hot.check_parent(r,dict(body,capture_parent='c'*24),'runtime'))
    (f/'state.json').write_text(json.dumps(dict(state,published=False)))
    reject(lambda:hot.check_parent(r,body,'runtime'))
    with patch.object(e.c.iteration,'trial',side_effect=lambda t:(r/'trials'/t,{})),patch.object(e,'ROOT',r),patch.object(e,'inspect',side_effect=lambda t:dict(step=1,path='answer.json',task=t,mode='content')),patch.object(e.c,'mine',return_value=dict(fit_ready=True,matched=[dict(source='a',donor='b')])):
        for t in ['a','b']:
            d=r/'trials'/t
            d.mkdir()
            tile=dict(trial_id=t,parent=aid,source_id=t,runtime='runtime',branches={k:dict(case=v,target_path='answer.json',files={'L1':str(d/'file')}) for k,v in [('source','a'),('donor','b'),('protected','c')]})
            (d/'preaction-tile.json').write_text(json.dumps(tile))
            (d/'result.json').write_text(json.dumps(dict(capture_proofs=[[aid,'runtime']]*3)))
        assert len(e.get_bank(['a','b'],leader))==2
        reject(lambda:e.get_bank(['a','b'],dict(leader,adapter_id=None)))
        (d/'result.json').write_text(json.dumps(dict(capture_proofs=[[aid,'runtime']]*2)))
        reject(lambda:e.get_bank(['a','b'],leader))
print('PASS published parent only, runtime, provenance, all arms, stale and incomplete captures rejected')

