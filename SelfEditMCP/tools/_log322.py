import json,pathlib
p=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"87bf30dc94fb86709ca42904",
 "hypothesis":"на префиксе aa28e3d9/obs-gold-first (checkpoint 1, ошибка — неверный харнесс) свободная генерация исправит шаг сама",
 "counterexample":"все три ветки fail при wall 4000 / max_steps 3 (obs 4000 tok reasoning 2391; sham кэш идентичен; ctl-empty 4000 tok reasoning 2661) — ни исправления, ни различия",
 "decision":"сигнала нет; протокол paired-evidence-3 в этом прогоне; Sham схлопнулся в кэш (base_reused=1), повтор идентичных условий невозможен",
 "next_test":"сменить сложность/данные: брать префикс, где контроль уже проходит, и повышать трудность; не перебирать старые комбинации",
 "evidence":["trials/87bf30dc94fb86709ca42904/result.json","trials/logic-fork/first-choice321.json"]}
with p.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('appended; lines now', sum(1 for _ in p.open(encoding='utf-8')))
