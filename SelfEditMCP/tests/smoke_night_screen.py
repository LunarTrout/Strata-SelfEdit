from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from unittest.mock import patch
import server, trials_runner
with patch.object(trials_runner,"build_identity",side_effect=[dict(trial_runtime=t,status_ok=True) for t in ["a","b"]]):
    case=dict(input="x",target="y",max_tokens=10)
    assert server._bench_key(case,"off")!=server._bench_key(case,"off")
with patch.object(server,'load',return_value={'parent':'example'}),patch.object(server,'_free_gb',return_value=9),patch.object(server,'_bench_chat',side_effect=[
    dict(content='2',applied='example',finish='length'),dict(content='3',applied='candidate',finish='stop')]) as live:
    a=server._quick_eval_run("candidate",max_cases=1,effort='off')
    assert [c.args[1] for c in live.call_args_list]==['example','candidate']
    assert a['rows'][0]['verdict']=='unknown'
print('PASS cache runtime split, fresh parent, censored legs')
