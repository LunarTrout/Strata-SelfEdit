import json,pathlib
s=json.loads(pathlib.Path('trials/logic-fork/siblings.json').read_text(encoding='utf-8-sig'))
groups=[]
for c in s['contrasts']:
    yes=c.get('yes') or []; no=c.get('no') or []
    if yes and no: groups.append({'key':c['key'][:12],'task':(yes[0].get('source') or {}).get('id'),'n_pass':len(yes),'n_fail':len(no),
                                  'pass':[x['id'] for x in yes][:3],'fail':[x['id'] for x in no][:3]})
groups.sort(key=lambda g:-(g['n_pass']+g['n_fail']))
print('contrast groups with both outcomes:',len(groups))
for g in groups[:8]: print(g)
pathlib.Path('trials/logic-fork/contrast_groups.json').write_text(json.dumps(groups[:20],indent=1),encoding='utf-8')
