import json,pathlib
p=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"3d6db0de459c73525e7900bb",
 "hypothesis":"transition-a checkpoint 1 (после первой записи answer.json) даёт промежуточную сложность: часть веток проходит, часть нет",
 "counterexample":"все три fail; obs reasoning 3017/3097 tok, ctl-empty 1660/1720 tok и тоже fail; Sham снова из кэша (base_reused=1)",
 "decision":"сложность смещена вниз до 0% проходов — форк с испорченным первым действием слишком труден; нужен completed parent control до интерпретации весов (автофидбек route=cached)",
 "next_test":"bare-базовый прогон исходного манифеста replay-4967816e (transition-a/b/retained) на равном бюджете, чтобы получить Fresh base-исходы и уже потом сравнивать веса",
 "evidence":["trials/3d6db0de459c73525e7900bb/result.json"]}
with p.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines', sum(1 for _ in p.open(encoding='utf-8')))
