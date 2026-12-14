import hashlib,json,pathlib
a=pathlib.Path('trials/logic-fork/sib_pass_00ab3f2b.txt').read_text(encoding='utf-8')
b=pathlib.Path('trials/logic-fork/sib_fail_08997c21.txt').read_text(encoding='utf-8')
print('identical prompt+task:', a==b, hashlib.sha256(a.encode()).hexdigest()[:12], hashlib.sha256(b.encode()).hexdigest()[:12])
errs=json.loads(pathlib.Path('trials/logic-fork/sibling-errors.json').read_text(encoding='utf-8-sig'))['stats']
top=sorted(errs.items(), key=lambda kv:-sum(kv[1].values()))[:5]
print('dominant error classes:',[(k,v) for k,v in top])
p=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"(no new trial; archive analysis)",
 "hypothesis":"contrast-группы siblings.json дают обучающие пары",
 "counterexample":" measured: ключ группы = input_sha, значит pass/fail внутри одной группы имеют ИДЕНТИЧНЫЙ вход (проверено на 08ed6ac7: prompt+task побайтово равны) — это нестабильность, а не воспроизводимый провал",
 "decision":"метод: учиться не на парах одного входа, а на классе первой ошибки через разные задачи; доминирующий класс по sibling-errors: 0520fde7 missing_list=68, 0ca9ddb6 content_or_shape=50",
 "next_test":"собрать размеченные прогоны на разных входах одного класса ошибки, измерить активации, спроектировать фактор с designer-прогнозом и проверить причинно против sham/отрицательного/случайного контроля",
 "evidence":["trials/logic-fork/contrast_groups.json","trials/logic-fork/sibling-errors.json"]}
with p.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in p.open(encoding='utf-8')))
