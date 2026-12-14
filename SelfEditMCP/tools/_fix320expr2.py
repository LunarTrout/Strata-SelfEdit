import json,pathlib
p=pathlib.Path('trials/manifests/bbeh-paired-regressions-expr.json')
d=json.loads(p.read_text(encoding='utf-8-sig'))
d['experiment']['local_trial']="cea7a6de999acd96e5cc9ad0"
d['experiment']['note']="local evidence: diagnostic trial cea7a6de under the same adapter 6e1ec710, runtime fd9ff14b, grading workspace_tests, both_failed pair on obs branch"
p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
print(d['experiment'])
