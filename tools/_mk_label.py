import json,pathlib
d=json.loads(pathlib.Path('bench/bbeh-hard.json').read_text(encoding='utf-8-sig'))
cases=[]
for c in d['cases']:
    cases.append({'id':c['id'],'task':c.get('task'),'held_out':False,
                  'driver':{'id':'prompt','version':'1'},
                  'graders':[{'id':'exact_answer'}],
                  'input':{'prompt':c['input']},'oracle':{'answer':c.get('target') or c.get('answer')},
                  'max_tokens':8192})
bundle={'name':'traj323-label-bbeh7','promotion':'diagnostic',
        'note':'labeling runs on seven distinct official BBEH inputs; grader exact_answer against published targets',
        'experiment':{'source_family':'BIG-Bench Extra Hard (bbeh-hard)','local_trial':'1849b8709b63c6245ec742d2'},
        'budget':{'max_total_tokens':90000},'max_tokens':8192,'reasoning_effort':'max',
        'groups':[{'id':'label','defaults':{'driver':{'id':'prompt','version':'1'},'graders':[{'id':'exact_answer'}]},'cases':cases}]}
p=pathlib.Path('trials/manifests/traj323-label-bbeh7.json'); p.write_text(json.dumps(bundle,ensure_ascii=False,indent=1),encoding='utf-8')
print('cases',[c['id'] for c in cases],'oracle answers present',all(c['oracle']['answer'] for c in cases))
