import json,pathlib
p=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"(archive measurement, no new trial)",
 "hypothesis":"в siblings.json есть обучающие пары на разных входах",
 "counterexample":"измерено: по task 0ca9ddb6 всего ОДИН различимый input_sha (1d16f34d…) и он присутствует в обоих списках; задач с clean-входами на обеих сторонах = 0 из 1",
 "decision":"архив не содержит input-level пар: только нестабильность одного входа. Источник факторов должен быть НОВЫМИ размеченными прогонами на разных официальных задачах (BBEH/ARC), а не контрастами архива",
 "next_test":"собрать 3-4 официальных кейса с разными входами, прогнать bare как размечающие запуски, измерить активации probe_activations на их префиксах, спроектировать фактор с designer-прогнозом до submit_trial и проверить против sham/отрицательного/случайного контроля",
 "evidence":["trials/logic-fork/input_diversity.json","trials/logic-fork/arc_inputs.json"]}
with p.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in p.open(encoding='utf-8')))
