import json,pathlib
src=pathlib.Path('trials/manifests/bbeh-single-dyck_languages-0.json')
d=json.loads(src.read_text(encoding='utf-8-sig'))
print('promotion',d.get('promotion'),'max_tokens',d.get('max_tokens'),'effort',d.get('reasoning_effort'),'budget',d.get('budget'))
for g in d['groups']:
    for c in g['cases']:
        print(' ',c['id'],'held_out',c.get('held_out'),'graders',[x['id'] for x in c.get('graders',[])],'oracle',list((c.get('oracle') or {}).keys()),'max_tokens',c.get('max_tokens'))
d.setdefault('experiment',{})
d['experiment']={"source_family":"BIG-Bench Extra Hard (bbeh23)","local_trial":"1849b8709b63c6245ec742d2","note":"bare control on a single official case to place difficulty inside the measured band"}
out=pathlib.Path('trials/manifests/bbeh-single-dyck_languages-0-expr.json'); out.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
p=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"c5fa360d023b1b1891015f39",
 "hypothesis":"bare-контроль на шести BBEH-кейсах найдёт промежуточную сложность",
 "counterexample":"первая нога word_sorting-0 упала всего за 369 tok (reasoning 221) при wall 8192 — провал не бюджетный, а содержательный; триал ещё running",
 "decision":"полоса сложности измерена таблицей tools/band322.py: retained 1792–2273 tok без обрезки; transition-a 15300–16000 с обрезкой; форк-ветки 2048 лежат между (2633–3423) и дают и pass, и fail при одинаковом префиксе",
 "next_test":"bare-контроль на одном официальном кейсе dyck_languages-0 (expr-копия манифеста), чтобы đặtить сложность внутри полосы до сравнения весов",
 "evidence":["trials/logic-fork/band322.json","trials/manifests/bbeh-single-dyck_languages-0-expr.json"]}
with p.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in p.open(encoding='utf-8')))
