import json,pathlib
p=pathlib.Path('trials/manifests/traj320-economy.json')
d=json.loads(p.read_text(encoding='utf-8-sig'))
for c in d['groups'][0]['cases']:
    if c['id']=='retained': c['max_tokens']=6000; c['input']['step_tokens']=6000
    elif c['id']=='word_sorting-0': c['max_tokens']=4096
d['budget']={'max_total_tokens':30000}
d['note']+=' FIX2: wall 16000 caused infra abort on pi_workspace leg; use 6000.';
p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
print([ (c['id'],c.get('max_tokens')) for c in d['groups'][0]['cases']], d['budget'])
