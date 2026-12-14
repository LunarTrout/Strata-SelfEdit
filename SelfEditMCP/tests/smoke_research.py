"""Offline test of the actual runner, with fake generation only. No live model or user trials."""
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import research_gate as gate
import trials_runner as tr

def case(name, text, family=None, regression=False, workspace=False):
    return dict(id=name, family=family, held_out=bool(family), regression=regression,
                source=dict(dataset="fixture", id=text, revision="v1", url="https://example.invalid", grader="test"),
                driver={"id":"pi_workspace" if workspace else "prompt"},
                input={"task":text,"files":{}} if workspace else {"prompt":text},
                oracle=({"tests_code":"assert open('result.txt').read() == 'yes'"} if workspace else {"answer":"yes"}), graders=[{"id":"workspace_tests" if workspace else "exact_answer"}])

def fake(server,model,c,params,adapter,summary):
    success=c.get("regression") or adapter==target
    return dict(input_sha256=gate.key(c),adapter_ok=True, adapter_proof=[adapter or "off"],usage={"total_tokens":7},
                files={"result.txt":"yes" if success else "no"}, content="yes" if success else "no", pi_session="session-"+__import__("uuid").uuid4().hex)

def submit(cases, local=None):
    sub=dict(adapter_id=target,target_parent=parent,bundle_sha256="hash",bundle={
        "groups":[{"id":"g","cases":cases}],"promotion":"capability" if local else "diagnostic",
        "experiment":{"source_family":"F","local_trial":local}})
    tid=tr.record_id(sub)
    tr.write_json(root/"trials"/(tid+".json"),sub)
    tr.run_trial(tid)
    return tid,gate.load(root/"trials"/tid/"state.json")

assert not gate.strict_answer("Discuss (E)\nAnswer: (C)","(E)")
assert not gate.strict_answer("4\nThought 12","2")
assert gate.strict_answer("Explanation\n**Answer: 2**","2")
assert not gate.strict_answer("Answer: 4\nAnswer: 2","2")
assert gate.key(case("a","foo"))==gate.key(case("b","  foo "))
assert gate.branch(dict(model="m",tensor="t",unit_direction=[[0,1]]))==gate.branch(dict(model="m",tensor="t",unit_direction=[[0,-1]]))
with tempfile.TemporaryDirectory() as temp:
    root=Path(temp)
    parent=None
    with patch.object(tr,"ROOT",root), patch.object(tr,"resolve_server",return_value="fake"), \
         patch.object(tr,"build_identity",return_value={"trial_runtime":"runtime"}), \
         patch.object(tr,"server_profile",return_value={}),patch.object(tr,"adapter_compat",return_value={"ok":True}), \
         patch.object(tr,"run_bound_leg",side_effect=fake):
        for i in ("1","2"):
            target=i*24
            artifact=dict(model="m",parent=parent,tensor="t",unit_direction=[[0,1]],alpha=1)
            tr.write_json(root/"adapters"/(target+".json"),artifact)
            local,st=submit([case("a","local"+i),case("b","local"+i),case("guard","guard",regression=True)])
            assert st.get("leader") is None,st
            _,st=submit([case("a","fresh"+i,"F"),case("b","workspace"+i,"G",workspace=True),
                         case("guard","guard",regression=True)],local)
            assert st.get("published") and st["leader"]["adapter_id"]==target,st
            assert st["case_count"]==3+2*(int(i)-1)
            parent=target
        assert len(gate.retained(root,parent))==4
        assert gate.key(case("copy","fresh1")) in gate.exposures(root,"")
        tr.write_json(root/"activations"/"sample.json",{"prompt":"unseen in trials"})
        assert gate.key(case("copy","unseen in trials")) in gate.exposures(root,"")
print("PASS: strict grading, exposure, two generations, retained skills")

def check_python(code):
    return tr.grade({"graders":[{"id":"python_tests"}],"oracle":{"tests_code":code}},
                    "def identity(x): return x")[0]
assert not check_python("def test_never_called(): assert False")["passed"]
assert check_python("from answer import identity\nassert identity(1)==1")["passed"]
assert not check_python("from answer import identity\nassert identity(1)==0")["passed"]
with tempfile.TemporaryDirectory() as temp:
    agent=Path(temp)
    leader=dict(submission_id="abc",adapter_id="aa",trial_runtime="rt")
    for letter, status, trial in [("a","active","abc"),("b","paused","abc"),("c","active","other")]:
        tr.write_json(agent/"goals"/(letter*64+".json"),dict(status=status,selfEditCycle=True,trials=[trial]))
    assert gate.bind_active_editor(agent,leader,"http://127.0.0.1:8083","model",tr.write_json)==["a"*64]
    assert len(list((agent/"selfedit-bindings").glob("*.json")))==1
print("PASS: empty tests rejected and only subscribed active editor bound")
try:
    gate.validate_grader({"input":{"task":"x"},"driver":{"id":"workspace"},"graders":[{"id":"python_tests"}],"oracle":{}})
except ValueError: pass
else: raise AssertionError("unscorable workspace accepted")
print("PASS: missing branch grader rejected before inference")

import iteration
try:
    gate.validate_design([case("x","same"),case("y","same",regression=True)])
except ValueError as exc:
    assert "repeat" in str(exc)
else: raise AssertionError("copied target used as control")
hint=iteration.audit_leg({"content":"Analysis\n<yes>"},case("target","test"))
assert hint["possible_format_mismatch"]
assert not tr.grade(case("target","test"),"Analysis\n<yes>")[0]["passed"]
for leg in (dict(content="yes"),dict(content="",budget_wall=True,contract_budget_exhausted=True)):
    packet=dict(model="m",server="unused",mode="baseline",local_replay=True,diagnostic=True,
                max_tokens=50,cases=[dict(case(k,"target"),fresh_replay=True) for k in ("a","b")])
    with patch.object(tr,"server_profile",return_value={}),patch.object(tr,"build_identity",return_value={}), \
         patch.object(tr,"run_bound_leg",return_value=dict(leg,adapter_ok=True,usage={})) as gen:
        outcome=tr.evaluate(packet)
        assert gen.call_count==1 and "inconclusive" in outcome["summary"]["stop_reason"],outcome
print("PASS: duplicate control, diagnostic-only hint, early stop on success or truncation")
