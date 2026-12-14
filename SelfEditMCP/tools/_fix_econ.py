import json,pathlib
p=pathlib.Path('trials/manifests/traj320-economy.json')
d=json.loads(p.read_text(encoding='utf-8-sig'))
for c in d['groups'][0]['cases']:
    if c['id']=='retained':
        c['max_tokens']=16000; (c.setdefault('input',{}))['step_tokens']=16000
    elif c['id']=='word_sorting-0':
        c['max_tokens']=8192
d['budget']={'max_total_tokens':60000}
d['note']+=' FIX: explicit per-case max_tokens (previous run inherited 1024 for retained and truncated both legs).';
p.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
print([ (c['id'],c.get('max_tokens'),(c.get('input') or {}).get('step_tokens')) for c in d['groups'][0]['cases']], d['budget'])
