import json,pathlib
src=pathlib.Path('trials/manifests/traj323-label-bbeh7.json')
d=json.loads(src.read_text(encoding='utf-8-sig'))
d['name']='traj323-candidate-label323'
d['designer']={"method":"measured-label-contrast","mechanism":"project out mean(pass-fail) direction at L23 QSA output, difference_norm 2.1688",
 "falsifier":"loss on any previously passing case or no change in verdicts of the three failing cases",
 "p_repair":0.4}
out=pathlib.Path('trials/manifests/traj323-candidate-label323.json'); out.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
lp=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"85e05d4c21de2216b821f5fa",
 "hypothesis":"contains-градер даёт настоящие метки на разных входах",
 "counterexample":"подтверждено: 4 pass (time_arithmetic-0/1, web_of_lies-0, boolean_expressions-0) против 3 fail (word_sorting-0/1, web_of_lies-1); ноги из кэша, т.е. метки переградированы, не перегенерированы",
 "decision":"фактор построен из ЗАМЕРЕНных активаций этих размеченных входов (make_direction: positive=4 pass ids, negative=3 fail ids, difference_norm 2.1688, tensor blk.23.attn_output.weight), адаптер 3c2937a7e9b5bf87cf950e61; designer-прогноз зафиксирован ДО submit_trial (p_repair 0.4)",
 "next_test":"кандидат на том же пакете: ожидаем исправление 3 fail без loss на 4 pass; при loss — отбраковка и пересмотр механизма",
 "evidence":["trials/manifests/traj323-candidate-label323.json","trials/logic-fork/label_prompts.json"]}
with lp.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in lp.open(encoding='utf-8')))
