import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lab_drafts as d
from unittest.mock import patch,Mock
l={'adapter_id':None}
r=dict(adapter='frozen',plan=dict(captures=['a','b'],calibration=None))
root=Mock()
root.glob.return_value=[Path(__file__)]
folder=Mock()
folder.name='historical'
s=Mock()
from tempfile import TemporaryDirectory
with TemporaryDirectory() as td:
    from json import dumps
    p=Path(td)
    (p/'trials'/'old').mkdir(parents=True)
    (p/'trials'/'old'/'result.json').write_text(dumps({'baseline':[1]}))
    for k in ['a','b']:
        (p/'trials'/k).mkdir()
        (p/'trials'/k/'preaction-tile.json').write_text(dumps({'source_id':k}))
    with patch.object(d,'aligned',return_value=True),patch.object(d,'ROOT',p),patch.object(d,'check',return_value=(l,None,None)),patch.object(d,'drafts',return_value=[r]),patch.object(d.e,'history',return_value=[]),patch.object(d.e,'calibration',return_value=({},None)),patch.object(d.g,'records',return_value=[{}]),patch.object(d.g,'source_key',return_value='a') as key,patch.object(d.e,'spawn') as spawn,patch.object(d.q,'priority') as guard,patch.object(d,'emit'):
        assert d.dispatch() is None and not spawn.called
        key.return_value='unseen'
        guard.side_effect=ValueError('Development source exhausted')
        assert d.dispatch() is None and not spawn.called
        guard.side_effect=None
        d.e.history.side_effect=[[],[dict(plan=dict(r['plan'],calibration='old',frozen='frozen'),trial='tested')]]
        assert d.dispatch()=='tested' and spawn.call_count==1
        assert spawn.call_args.args[0]['frozen']=='frozen' and r['plan']['calibration'] is None
print('PASS frozen queue, source isolation, exhaustion and matching')

