import json,pathlib
lp=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"b34aa774bfdcf3b6619e262f",
 "hypothesis":"измеренный фактор pass-vs-fail (difference_norm 2.1688) исправит word_sorting-0/1 и web_of_lies-1 без loss",
 "counterexample":"word_sorting-0 both_failed; word_sorting-1 initial win НЕ подтверждён reverse-прогоном (reverse: both_failed) -> invalid; adapter_mismatch=true помечен рантаймом; wins=0",
 "decision":"нельзя считать unconfirmed win результатом; нужен свежий reverse-order повтор с уникальным run_id/fresh_replay для подтверждения, иначе это шум",
 "next_test":"повтор того же адаптера на том же пакете (fresh pair), затем designer_review и решение о механизме",
 "evidence":["trials/b34aa774bfdcf3b6619e262f/result.json"]}
with lp.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in lp.open(encoding='utf-8')))
