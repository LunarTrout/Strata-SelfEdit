from pathlib import Path
import tempfile,sys,json
from unittest.mock import patch,Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lab_author as a
def leg(value):
    return dict(content=json.dumps(value),adapter_ok=True,adapter_proof=['off'],finish='stop')
good=dict(hypothesis='A specific hypothesis',prediction='A specific prediction',falsifier='Reject if control fails',layers=[3],rate=.1,method='ridge')
bad=leg(dict(good,falsifier=['content','17']))
def request():
    return a.request_choice(['a','b'],dict(trial_runtime='r'),Mock(),{},None,{'3'},'prompt')
with tempfile.TemporaryDirectory() as td,patch.object(a,'D',Path(td)),patch.object(a,'check'),patch.object(a,'emit') as emit,patch.object(a.e.c.r,'run_bound_leg') as run:
    run.side_effect=[bad,bad,bad,leg(good)]
    assert request() is None and emit.call_args.kwargs['reason']=='writer_schema'
    assert request()[0]==good
    run.side_effect=[dict(bad,adapter_ok=False)]
    try:request()
    except ValueError:pass
    else:raise AssertionError('unverified author accepted')
print('PASS quarantine, retry, verified recovery, identity failure stops')
