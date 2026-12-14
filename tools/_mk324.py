import json,pathlib
src=pathlib.Path('trials/manifests/traj323-label-bbeh7.json')
d=json.loads(src.read_text(encoding='utf-8-sig'))
stable_pass={'time_arithmetic-0','time_arithmetic-1'}
stable_fail={'word_sorting-0','web_of_lies-1','boolean_expressions-0'}
drop={'word_sorting-1','web_of_lies-0'}   # unstable in 3 runs -> excluded
for g in d['groups']:
    g['cases']=[c for c in g['cases'] if c['id'] in stable_pass|stable_fail]
    for c in g['cases']:
        c['fresh_replay']=True
        c['held_out']=c['id'] in stable_pass
d['name']='traj324-majority'
d['designer']={"method":"majority-label-contrast",
 "mechanism":"project out mean(stable-pass - stable-fail) at L23 QSA output using per-prompt activations measured from the same seven prompts; labels taken by majority over three independent fresh bare runs (ta-0/ta-1 pass 3/3; ws-0/wol-1/bool-0 fail 3/3)",
 "falsifier":"loss on any held-out stable pass, or no verdict change on the three stable failures",
 "p_repair":0.45}
out=pathlib.Path('trials/manifests/traj324-majority.json'); out.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
lp=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"3a1dbbdcd8913432068a033e",
 "hypothesis":"третий независимый bare-прогон тех же семи входов стабилизирует метки",
 "counterexample":"метки Third: pass ws-1/ta-0/ta-1, fail ws-0/wol-0/wol-1/bool-0; свод по трём прогонам -> стабильны только ta-0,ta-1 (pass 3/3) и ws-0,wol-1,bool-0 (fail 3/3); ws-1 и wol-0 нестабильны и исключены из обучения",
 "decision":"группировка фактора переопределена по majority, а не по одному прогону; пер-промптовые activation ids переиспользованы (730463aa,4f75f984 = stable pass; bbd3ebb6,cd1f13d3 = stable fail)",
 "next_test":"make_direction на majority-группах -> designer p_repair 0.45 до submit_trial на траектории с двумя held_out",
 "evidence":["trials/manifests/traj324-majority.json","trials/3a1dbbdcd8913432068a033e/result.json"]}
with lp.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in lp.open(encoding='utf-8')),'cases',[c['id'] for c in d['groups'][0]['cases']])
