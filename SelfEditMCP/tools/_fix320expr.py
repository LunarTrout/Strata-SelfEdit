import json,pathlib
p=pathlib.Path('trials/manifests/bbeh-paired-regressions-expr.json')
d=json.loads(p.read_text(encoding='utf-8-sig'))
d['experiment']['local_trial']="88f390f0c81e344bec5891f8"
d['experiment']['note']="copy of bbeh-paired-regressions; local_trial names the diagnostic fork trial 88f390f0 (same prefix, both_failed pair)"
p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps(d['experiment'],ensure_ascii=False))
