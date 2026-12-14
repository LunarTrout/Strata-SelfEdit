import json,pathlib
src=pathlib.Path('trials/manifests/bbeh-paired-regressions.json')
d=json.loads(src.read_text(encoding='utf-8-sig'))
d['experiment']={"source_family":"bbeh23 (BIG-Bench Extra Hard, arXiv 2502.19187v2)","local_trial":True,"note":"copy of bbeh-paired-regressions with experiment metadata required by preflight"}
out=pathlib.Path('trials/manifests/bbeh-paired-regressions-expr.json')
out.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
print('cases:',[c['id'] for g in d['groups'] for c in g['cases']],'held_out:',[c.get('held_out') for g in d['groups'] for c in g['cases']])
print('budget',d.get('budget'),'max_tokens',d.get('max_tokens'),'wrote',out)
