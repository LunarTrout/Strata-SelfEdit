import json,pathlib
p=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"69f87180831c24520845f5c3",
 "hypothesis":"композиция low-energy L23 + GDN L22 исправит воспроизводимый probe-0 без регрессии на проходящих кейсах",
 "counterexample":"LOSS на probe-1 (base passed, candidate failed), tie на protected regression, both_failed на probe-0; tokens_saved_total_on_joint_pass = -12937; designer_review: ancestry predates_evidence для обоих компонентов — факторы старше наблюдения",
 "decision":"кандидат отбракован (автофидбек route=regression). Метод: старые нулевые правки не комбинировать; новый фактор обязан происходить из ЗАМЕРЕНного размеченного прогона той же задачи, а не из архивных proposal-файлов; у старых факторов допустима только роль родителя/контроля",
 "next_test":"измерить активации на размеченных прогонах (probe_activations/make_direction) и проверить причинный эффект локальной подмены против sham, отрицательного знака и случайного контроля той же нормы до submit_trial",
 "evidence":["trials/69f87180831c24520845f5c3/result.json","trials/logic-fork/pi-experience.jsonl"]}
with p.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in p.open(encoding='utf-8')))
