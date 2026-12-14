from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import transfer_queue as q
from unittest.mock import patch,Mock
def rejected(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('Expected block')
leader={'adapter_id':None}
live=Mock(return_value=(leader,None,None))
with patch.object(q.e,'live',live),patch.object(q,'subscribe') as sub,patch.object(q,'queue') as queue:
    queue.return_value=[]
    assert q.advance()['status']=='empty'
    queue.return_value=[dict(status='running',transfer='x')]
    assert q.advance()['transfer']=='x'
    sub.assert_called_once_with('x')
    queue.return_value=[dict(status='invalid',transfer='z')]
    rejected(q.advance)
    b={'groups':[dict(id='x',cases=[dict(source=dict(id='a',dataset='ds'))])]}
    plan={'children':[{}]}
    with patch.object(q,'CONFIG',Path(__file__)),patch.object(q.e.c.iteration,'trial',return_value=(None,{'bundle':b})):
        rejected(lambda:q.priority(leader,[dict(trial='t')],plan,b))
        queue.return_value=[dict(status='failed',adapter='unsafe',loss=True)]
        rejected(lambda:q.priority(leader,[],{'children':[{'from':['unsafe']}]},b))
        queue.return_value=[]
        with patch.object(q.g,'load',return_value={'source_id':'same'}):
            rejected(lambda:q.priority(leader,[dict(plan={'captures':['old']})]*8,dict(plan,captures=['new']),b))
        q.priority(leader,[dict(trial='t')]*7,plan,b)
        rejected(lambda:q.priority(leader,[dict(trial='t')]*8,plan,b))
print('PASS transfer priority, no duplicate active work, invalid quarantine, discovery budget')
