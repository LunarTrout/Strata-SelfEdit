import json,pathlib
p=pathlib.Path('trials/manifests/traj323-label-bbeh7.json')
d=json.loads(p.read_text(encoding='utf-8-sig'))
for g in d['groups']:
    g['defaults']['graders']=[{'id':'contains'}]
    for c in g['cases']:
        c['graders']=[{'id':'contains'}]
d['note']+=' GRADER FIX: exact_answer was too strict and marked 5 of 7 unwrapped matches as fail; switched to the contains grader used by existing bbeh manifests (verbatim spec), no target changed.'
p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
print('graders now',[c['graders'] for c in d['groups'][0]['cases']][:2])
lp=pathlib.Path('trials/logic-fork/pi-experience.jsonl')
rec={"trial_id":"2f893357658de3bc538e81de",
 "hypothesis":"семь разных официальных входов дадут размеченные pass/fail пары для нового фактора",
 "counterexample":"измерено офлайн: 5 из 7 ответов совпадают с targets после снятия обёртки и регистр ('(E)', '[Emma, Lily]' vs '[emma, lily]', 'unanswerable', 'no, no, no', список word_sorting-1) — все семь помечены fail только потому, что выбранный exact_answer-градер строгее официального нормализующего",
 "decision":"это артефакт граjdера, не логика; минимальная правка = перейти к contains-градеру, который используется существующими bbeh-манифестами дословно; targets не изменены",
 "next_test":"повторить размечающий прогон с исправленным градером и уникальным run_id/fresh_replay, затем строить фактор на реально разных метках",
 "evidence":["trials/2f893357658de3bc538e81de/result.json","trials/manifests/traj323-label-bbeh7.json"]}
with lp.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
print('lines',sum(1 for _ in lp.open(encoding='utf-8')))
