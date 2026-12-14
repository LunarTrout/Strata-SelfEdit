import json,pathlib
p=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"3d50eb431a35f229fdbf415f",
 "hypothesis":"split пары воспроизводится при fresh_replay (probe-0 fail, probe-1/2 + protected pass)",
 "counterexample":"подтверждено: probe-0 fail 3050 tok (reasoning 2720), probe-1 pass 4020, probe-2 pass 6689, protected pass 13251; base_reused=0 -> это свежая пара, не повтор id",
 "decision":"есть воспроизводимый отказ и проходящие контроли в том же пакете -> можно строить направленную правку и сравнивать причинно",
 "next_test":"кандидат-пары на этом же манифесте: fresh_replay, уникальный run_id, sham/отрицательный/случайный контроль равной нормы, protocol paired-evidence-3",
 "evidence":["trials/3d50eb431a35f229fdbf415f/result.json"]}
with p.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in p.open(encoding='utf-8')))
for f in ('low-energy-input-l23.proposal.json','gdn-l22-contrast.proposal.json','neg-mildest-l23.proposal.json'):
    d=json.loads((pathlib.Path('trials/evolution')/f).read_text(encoding='utf-8-sig'))
    print(f, d.get('tensor'), d.get('rank'))
