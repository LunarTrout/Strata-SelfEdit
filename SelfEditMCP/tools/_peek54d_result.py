import json,pathlib
d=json.loads(pathlib.Path('trials/54d10c9be7b75f051af0d0f3/result.json').read_text(encoding='utf-8-sig'))
print('adapter_id',d.get('adapter_id'),'status',d.get('status'),'stage',d.get('stage'))
s=d.get('summary',{})
for k in ('pairs','wins','losses','ties','both_failed','passed','status','tokens_spent','stop_reason','partial'):
    print(k,'=',s.get(k))
print('cases:',json.dumps(d.get('cases'),ensure_ascii=False)[:1200])
sub=json.loads(pathlib.Path('trials/54d10c9be7b75f051af0d0f3.json').read_text(encoding='utf-8-sig'))
print('submission adapter_id',sub.get('adapter_id'),'target_parent',sub.get('target_parent'),'baseline_id',sub.get('baseline_id'),'hypothesis',str(sub.get('hypothesis'))[:300])
