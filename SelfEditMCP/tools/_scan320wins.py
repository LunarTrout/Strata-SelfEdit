import json,pathlib
root=pathlib.Path('trials')
STRICT={'contains','nonempty','regex','numeric'}
wins=[]
for p in sorted(root.glob('*/result.json')):
    tid=p.parent.name
    try: r=json.loads(p.read_text(encoding='utf-8-sig'))
    except Exception: continue
    pairs=r.get('pairs') or []
    w=[x for x in pairs if x.get('verdict')=='win']
    if not w: continue
    sub=root/(tid+'.json')
    s=json.loads(sub.read_text(encoding='utf-8-sig')) if sub.is_file() else {}
    sm=(r.get('summary') or {})
    grads=None
    wins.append({'trial':tid,'adapter':s.get('adapter_id'),'promotion':sm.get('promotion'),'status':r.get('status'),
                 'n_wins':len(w),'n_pairs':len(pairs),'wins':[(x.get('case'),x.get('reason')) for x in w],
                 'runtime':(sm.get('identity') or {}).get('trial_runtime'),'protocol':sm.get('research_protocol')})
out=pathlib.Path('trials/logic-fork/traj320_win_inventory.json')
out.write_text(json.dumps(wins,ensure_ascii=False,indent=1),encoding='utf-8')
print('trials with >=1 win verdict:',len(wins))
for w in wins[:15]: print(w['trial'][:12],w['adapter'],w['promotion'],w['status'],'wins',w['n_wins'],'/',w['n_pairs'],[x[0] for x in w['wins']][:3])
