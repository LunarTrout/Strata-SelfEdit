import json,pathlib
sub=json.loads(pathlib.Path('trials/2f416d92647512600f5627fc.json').read_text(encoding='utf-8-sig'))
b=sub['bundle']
for g in b['groups']:
    for c in g['cases']:
        c['fresh_replay']=True
b['experiment']={"source_family":"ARC-AGI-2 0ca9ddb6","local_trial":"2f416d92647512600f5627fc","note":"repeat control on the identical-input fail/pass pair; fresh_replay to avoid cache"}
out=pathlib.Path('trials/manifests/pair320-repeat-expr.json'); out.write_text(json.dumps(b,ensure_ascii=False,indent=1),encoding='utf-8')
p=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"2f416d92647512600f5627fc",
 "hypothesis":"пара probe-0(fail)/probe-1(pass) даёт directed-правку: первая ошибка выбора правила до записи",
 "counterexample":"измерено: prompt tokens ИДЕНТИЧНЫ (sha 29f1c27a…, 1296 токенов) и task.json идентичен (sha 3c4bf5fc…, 1361 chars) — различие не в входе, а в независимых сессиях; значит factor из префикс-состояний эту пару не объясняет",
 "decision":"метод изменён: не строить факторы по входу пары, а сначала измерить воспроизводимость split повторами (fresh_replay), иначе это шум",
 "next_test":"bare-повтор на том же манифесте с fresh_replay=true и уникальным run_id, protocol paired-evidence-3",
 "evidence":["trials/logic-fork/pair_fail.txt","trials/logic-fork/task_pass.json","trials/manifests/pair320-repeat-expr.json"]}
with p.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in p.open(encoding='utf-8')))
