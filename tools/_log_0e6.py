import json,pathlib
lp=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"0e6055466d29e336f25848c8",
 "hypothesis":"свежая пара подтвердит win фактора 3c2937a7",
 "counterexample":"0 wins, 2 ties, 5 both_failed; tokens_saved_on_joint_pass=262; и главное — base-метки того же входа изменились между прогонами (было 4 pass, стало 2 pass: web_of_lies-0 и boolean_expressions-0 перешли в fail)",
 "decision":"фактор построен на НЕСТАБИЛЬНЫХ метках; метод: меткиmust быть усреднены по повторам (majority) до fit, иначе контраст шумовой",
 "next_test":"bare-повтор с fresh_replay на том же пакете для оценки стабильности меток, затем majority-лейблы и новый фактор с designer-прогнозом",
 "evidence":["trials/0e6055466d29e336f25848c8/result.json"]}
with lp.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in lp.open(encoding='utf-8')))
