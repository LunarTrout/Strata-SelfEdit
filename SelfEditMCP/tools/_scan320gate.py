import json,pathlib
root=pathlib.Path('trials')
RT='fd9ff14bf0d036d1ec5e40fb998f6d8ce2a3c231c68dac6e153c5f64150e3fd6'
PROT='paired-evidence-2'
rows=[]
for p in sorted(root.glob('*/result.json')):
    tid=p.parent.name
    try: r=json.loads(p.read_text(encoding='utf-8-sig'))
    except Exception: continue
    pairs=r.get('pairs') or []
    w=[x for x in pairs if x.get('verdict')=='win']
    sm=r.get('summary') or {}
    ident=(sm.get('identity') or {})
    rows.append({'trial':tid,'wins':len(w),'pairs':len(pairs),'protocol':sm.get('research_protocol'),
                 'rt_ok':ident.get('trial_runtime')==RT,'promotion':sm.get('promotion'),
                 'adapter':json.loads((root/(tid+'.json')).read_text(encoding='utf-8-sig')).get('adapter_id') if (root/(tid+'.json')).is_file() else None,
                 'cases':[x.get('case') for x in w]})
cand=[x for x in rows if x['wins']>=2 and x['protocol']==PROT and x['rt_ok']]
print('total trials scanned',len(rows),'with >=2 wins:',sum(1 for x in rows if x['wins']>=2),
      '| also protocol+runtime ok:',len(cand))
for c in cand[:10]: print(c)
pathlib.Path('trials/logic-fork/traj320_gate_candidates.json').write_text(json.dumps({'runtime':RT,'protocol':PROT,'candidates':cand},ensure_ascii=False,indent=1),encoding='utf-8')
