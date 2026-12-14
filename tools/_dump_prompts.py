import json,pathlib
d=json.loads(pathlib.Path('trials/manifests/traj323-label-bbeh7.json').read_text(encoding='utf-8-sig'))
cases={c['id']:c['input']['prompt'] for g in d['groups'] for c in g['cases']}
fails=['word_sorting-0','word_sorting-1','web_of_lies-1']
passes=['time_arithmetic-0','time_arithmetic-1','web_of_lies-0','boolean_expressions-0']
out={'fail':{k:cases[k] for k in fails},'pass':{k:cases[k] for k in passes}}
pathlib.Path('trials/logic-fork/label_prompts.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf-8')
print({k:len(v) for k,v in cases.items()})
