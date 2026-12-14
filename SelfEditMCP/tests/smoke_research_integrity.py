"""Exercise counterexamples through the real packet executor without GPU."""
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import research_gate as g
import trials_runner as r
import integrity_check
integrity_check.verify()
def case(task,source,held=False):
    return dict(case=task,input=dict(prompt=task),driver=dict(id='pi_prompt',version='1'),
                source=dict(dataset='test',id=source),held_out=held,
                oracle=dict(answer='ok'),graders=[dict(id='exact_answer')])
for x,y in [(case('x','a'),case('x','b',True)),(case('x','a',True),case('z','a')),
            (case('x','a',True),case('x','b',True))]:
    try: g.validate_design([x,y])
    except ValueError: pass
    else: raise AssertionError("leaked holdout")
g.validate_design([case('x','a'),case('x','a')])

def replay(outcomes, hashes='aaaa', budget=5000, sessions='1234'):
    calls=[]
    def fake(server,model,c,params,adapter,summary):
        i=len(calls)
        calls.append(adapter)
        return dict(content=outcomes[i],adapter_ok=True,adapter_proof=[adapter or 'off'],
                    input_sha256=hashes[i],pi_session=sessions[i],usage=dict(total_tokens=30))
    c=case('x','a')
    c.update(fresh_replay=True,max_tokens=256)
    packet=r.packet_from_manifest(dict(adapter_id='test'),[c],dict(promotion='diagnostic'),'fake','fake',budget,256)
    with patch.object(Path,'is_file',return_value=True),patch.object(r,'adapter_compat',return_value={'ok':True}),patch.object(r,'build_identity',return_value={}),patch.object(r,'server_profile',return_value={}),patch.object(r,'run_bound_leg',side_effect=fake):
        o=r.evaluate(packet)
    assert calls==[None,'test','test',None][:len(calls)],calls
    assert o['summary']['tokens_spent']==30*len(calls),o['summary']
    assert o['pairs'],o['summary']['stop_reason']
    return o['pairs'][0]['verdict']
assert replay(['no','ok','ok','no'])=='win'
assert replay(['no','ok','ok','ok'])=='invalid'
assert replay(['no','ok','no','no'])=='invalid'
assert replay(['no','ok','no','ok'])=='loss'
assert replay(['no','ok'],hashes='ab')=='invalid'
assert replay(['no','ok','ok','no'],sessions='1212')=='invalid'
assert replay(['no','ok'],budget=60)=='invalid'
print("PASS holdout identities, ABBA, noise, reversal, inputs, sessions, budget")



