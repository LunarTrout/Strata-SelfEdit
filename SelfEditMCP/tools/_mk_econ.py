import json,pathlib
rep=json.loads(pathlib.Path('trials/manifests/replay-4967816e6e5a3103b8a1310a.json').read_text(encoding='utf-8-sig'))
bal=json.loads(pathlib.Path('trials/manifests/balanced-dual-baseline.json').read_text(encoding='utf-8-sig'))
ret=[c for g in rep['groups'] for c in g['cases'] if c['id']=='retained'][0]
ws=[c for g in bal['groups'] for c in g['cases'] if c['id']=='word_sorting-0'][0]
out={'name':'traj320-economy','promotion':'diagnostic',
     'note':'economy-at-joint-pass measure: retained (91 ties / 125 pairs, base stable) copied verbatim + word_sorting-0 (19 ties / 32). No new gold, no prompt changes.',
     'experiment':{'source_family':'ARC-AGI-2 replay + BIG-Bench Extra Hard','local_trial':'1849b8709b63c6245ec742d2'},
     'budget':{'max_total_tokens':200000},
     'groups':[{'id':'economy','cases':[ret,ws]}]}
p=pathlib.Path('trials/manifests/traj320-economy.json')
p.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
print('wrote',p,'cases',[c['id'] for c in out['groups'][0]['cases']])
