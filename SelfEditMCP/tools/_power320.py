import json,math,pathlib
s=json.loads(pathlib.Path('trials/logic-fork/traj320_signal_all.json').read_text(encoding='utf-8'))['summary']
def n_needed(p1,p2,alpha_z=1.96,power_z=0.84):
    p=(p1+p2)/2
    num=(alpha_z*math.sqrt(2*p*(1-p))+power_z*math.sqrt(p1*(1-p1)+p2*(1-p2)))**2
    d=(p1-p2)**2
    return math.ceil(num/d) if d>0 else None
b=s['base_legs']; c=s['candidate_legs']
pb=b['harness_ok']/b['legs']; pc=c['harness_ok']/c['legs']
ab=b['gold_accuracy']; ac=c['gold_accuracy']
res={'harness_ok':{'base':round(pb,4),'cand':round(pc,4),'diff':round(pb-pc,4),
     'n_per_arm_for_80pct_power':n_needed(pb,pc)},
     'gold_accuracy':{'base':ab,'cand':ac,'diff':round(ab-ac,4),
     'n_per_arm_for_80pct_power':n_needed(ab,ac)},
     'observed_n':{'base_legs':b['legs'],'candidate_legs':c['legs']}}
pathlib.Path('trials/logic-fork/traj320_power.json').write_text(json.dumps(res,indent=1),encoding='utf-8')
print(json.dumps(res,indent=1))
