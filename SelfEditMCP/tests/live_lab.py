import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab_author import *
l,s,slots=check()
params=g.load(next(ROOT.glob('trials/b63ab*/result.json')))['baseline'][0]['params']
params.update(max_tokens=2048,wall=2048,reasoning_budget_tokens=2048)
case=dict(driver=dict(id='pi_prompt'),input=dict(prompt='Research review: Six locally successful edits derived from one pair of ARC tasks produced zero held-out wins and one control loss. Propose a falsifiable alternative explanation and a development-only negative control for the next weight experiment. No code. Limit response to 90 words.'))
leg=e.c.r.run_bound_leg(s.TRIAL_SERVER,s.TRIAL_MODEL,case,params,l['adapter_id'],dict(lease_overhead_s=0.))
e.c.r.write_json(D/'review.json',leg)
print({k:leg.get(k) for k in ('error','adapter_ok','adapter_proof','finish','content','pi_session')})
assert leg.get('adapter_ok') and leg.get('finish')=='stop' and leg.get('content')
