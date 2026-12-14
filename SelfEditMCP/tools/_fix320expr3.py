import json,pathlib
p=pathlib.Path('trials/manifests/bbeh-paired-regressions-expr.json')
d=json.loads(p.read_text(encoding='utf-8-sig'))
d['experiment']['local_trial']="de79cc9952fbb9468a9d2367"
d['experiment']['note']="clean local evidence: de79cc99 (partial=false, losses=0, pairs=3 all both_failed, 35585/40000 tok) under adapter 6e1ec710, runtime fd9ff14b, grading workspace_tests"
p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
print(d['experiment'])
