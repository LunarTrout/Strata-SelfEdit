import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lab_author as a
from unittest.mock import patch,Mock
import lab
x=dict(hypothesis='generic hypothesis',prediction='a prediction',falsifier='specific rejection',layers=[1,3],rate=.1,method='blend')
assert a.validate(x,{'1','3'})==x
for bad in (dict(rate=float('nan')),dict(layers=[True]),dict(layers=[1,1]),dict(layers=[9]),dict(proposal='leader.json'),dict(method='eval'),dict(parent='mine'),dict(graders=[]),dict(rate=-1),dict(layers=['../'])):
    try:a.validate(dict(x,**bad),{'1','3'})
    except ValueError:continue
    raise AssertionError(bad)
s=Mock()
s.baseline_trial.return_value={'trial_id':'t'}
with patch.object(lab,'check',return_value=({'adapter_id':None},s,{})),patch.object(lab,'emit'):
    lab.probe('0c786b71','0b17323b')
    b=s.baseline_trial.call_args.kwargs['trial_bundle']
    rows=b['groups'][0]['cases']
    assert [r['regression'] for r in rows]==[False,False,True]
    assert all(r['fresh_replay'] and r['max_tokens']==b['max_tokens'] and r['reasoning_effort']=='max' and not r['held_out'] for r in rows)
    assert rows[0]['input']==rows[1]['input']!=rows[2]['input']
print('PASS schema, author boundaries, calibration roles and budget')
row=dict(case='probe-0',tokens=12000,cut=True,finish='length')
other=dict(case='probe-1',tokens=8100,cut=False,finish='stop')
control=dict(other,case='protected')
assert lab.budget([])==12000
assert lab.budget([row,other,control])==20480
assert lab.budget([dict(row,tokens=29000)])==30000
v=dict(target='arc',limit=12000)
labels={'probe-0':'fail','probe-1':'fail','protected':'pass'}
h=[(v,[row,other,control],labels)]
assert lab.retry_candidate(h)==(v,20192)
assert not lab.retry_candidate(h+h)
assert not lab.retry_candidate([(v,[row,other,control],dict(labels,protected='fail'))])
assert not lab.retry_candidate([(v,[row,other,control],dict(labels,**{'probe-1':'pass'}))])
print('PASS censored demand, hard ceiling, single retry, controls')
