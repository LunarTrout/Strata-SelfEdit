import json,pathlib
src=pathlib.Path('trials/manifests/balanced-dual-baseline.json')
d=json.loads(src.read_text(encoding='utf-8-sig'))
d['experiment']={"source_family":"BIG-Bench Extra Hard (bbeh23)","local_trial":"1849b8709b63c6245ec742d2","note":"bare parent control on six bbeh cases; economy+quality separated"}
out=pathlib.Path('trials/manifests/balanced-dual-baseline-expr.json')
out.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
p=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"6012c7f02f0d2cf22815a16c",
 "hypothesis":"bare-контроль на исходном манифесте transition-a/b/retained даст свежие base-исходы при равном бюджете",
 "counterexample":"transition-a нога израсходовала 16000 tok (reasoning 15127) и упала: 'exhausted the declared generation budget'; partial, stop_reason 'Local baseline inconclusive'",
 "decision":"difficulty band измерен: retained проходит за 2273 tok, transition-a не проходит даже за 16000 -> нужен кейс между; форки с испорченным первым действием слишком трудны",
 "next_test":"bare-контроль на шести BBEH-кейсах (word_sorting-0 и др.) через expr-копию манифеста, чтобы найти промежуточную сложность до интерпретации весов",
 "evidence":["trials/6012c7f02f0d2cf22815a16c/result.json","trials/manifests/balanced-dual-baseline-expr.json"]}
with p.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in p.open(encoding='utf-8')))
