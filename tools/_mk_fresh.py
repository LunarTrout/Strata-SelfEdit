import json,pathlib
src=pathlib.Path('trials/manifests/traj323-candidate-label323.json')
d=json.loads(src.read_text(encoding='utf-8-sig'))
for g in d['groups']:
    for c in g['cases']: c['fresh_replay']=True
d['name']='traj323-confirm-fresh'
out=pathlib.Path('trials/manifests/traj323-confirm-fresh.json'); out.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
print('cases fresh:',[c.get('fresh_replay') for c in d['groups'][0]['cases']][:3])
