import sys,tempfile,json
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import trials_runner as r
from trial_feedback import feedback
case=dict(oracle=dict(tests_code="""from pathlib import Path
from solution import solve
assert sorted(p.name for p in Path('.').glob('*.py')) == ['solution.py']
assert solve() == 3"""),graders=[dict(id="workspace_tests")])
leg=dict(files={"solution.py":"def solve(): return 3"},adapter_ok=True)
assert r.grade_leg(case,leg)["verdict"]=="pass"
assert r.grade_leg(case,dict(leg,files={"solution.py":"def solve(): return 4"}))["verdict"]=="fail"
with patch('workspace_driver.grade_workspace',return_value=(False,'hidden tests timed out after 60 s')):
    assert r.pair_verdict(case,leg,leg,{})[0]=='error'
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'q.base.json'
    row=dict(case='q',verdict='both_failed')
    for data,want in [({},'fork'),({'budget_wall':True},'generation_budget'),
                      ({'budget_wall':True,'tool_budget_exhausted':True},'action_budget')]:
        p.write_text(json.dumps(data))
        assert feedback([row],Path(d))['route']==want
    assert feedback([dict(row,verdict='loss')],Path(d))['route']=='regression'
print('PASS grader isolation, false positive control, timeout exclusion and feedback routing')

probe=dict(case="probe",input=dict(prompt="p"),driver=dict(id="pi_prompt",version="1"),
           oracle=dict(answer="ok"),graders=[dict(id="exact_answer")],
           diagnostic_role="sham",max_tokens=256,fresh_replay=False)
packet=r.packet_from_manifest(dict(adapter_id=None),[probe],dict(promotion="baseline"),"fake","fake",5000,256)
with patch.object(r,"build_identity",return_value={}),patch.object(r,"server_profile",return_value={}),patch.object(r,"cache_get",side_effect=AssertionError("reused sham")),patch.object(r,"run_bound_leg",return_value=dict(content="ok",adapter_ok=True,adapter_proof=["off"],usage=dict(total_tokens=30))) as gen:
    outcome=r.evaluate(packet)
    assert gen.call_count==1 and outcome["summary"]["base_reused"]==0
print("PASS independent generation on diagnostic baseline")

from trial_feedback import format_signal
graders=[dict(id="exact_answer",passed=False,detail="expected '11'")]
assert format_signal(dict(content="steps\n\\boxed{11}"),graders)
assert not format_signal(dict(content="\\boxed{11}\n12"),graders)
assert not format_signal(dict(content="\\boxed{12}"),graders)
assert not format_signal(dict(content="\\boxed{11}",budget_wall=True),graders)
assert not r.grade(dict(oracle=dict(answer="11"),graders=[dict(id="exact_answer")]),"steps\n\\boxed{11}")[0]['passed']
print("PASS output format separated, original grader still strict")
