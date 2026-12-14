import json,pathlib,re,statistics
ids=['07df8b7f065f5433fbc2d041','a41a2d30a4d820fc35fe14a7','88f390f0c81e344bec5891f8','cea7a6de999acd96e5cc9ad0',
     'de79cc9952fbb9468a9d2367','4781d603f1e6e243dccb3e93','10706d2698203148c7da09b0','1b538e5f923e6ef1ec491bf2','2c0d604a82adb9d151c5d099']
rows=[]
for tid in ids:
    F=pathlib.Path('trials')/tid
    if not F.is_dir(): continue
    for p in sorted(list(F.glob('*.base.json'))+list(F.glob('*.candidate.json'))):
        d=json.loads(p.read_text(encoding='utf-8-sig')); files=d.get('files') or {}
        src=' '.join(v for k,v in files.items() if k!='move.py')
        low=src.lower()
        rows.append({'trial':tid[:8],'leg':p.name,'steps':d['steps'],'finish':d['finish'],
                     'tok':d['usage']['completion_tokens'],
                     'reasoning':d['usage']['completion_tokens_details']['reasoning_tokens'],
                     'tok_per_step':round(d['usage']['completion_tokens']/max(1,d['steps']),1),
                     'independent_markers':[m for m in ('random','product','itertools','enumerate') if m in low],
                     'harness_chars':len(src)})
def agg(sel):
    t=[r['tok'] for r in sel]; s=[r['steps'] for r in sel]
    return {'n':len(sel),'median_tok':statistics.median(t) if t else None,'median_steps':statistics.median(s) if s else None,
            'with_independent_check':sum(1 for r in sel if r['independent_markers'])}
bare=[r for r in rows if r['trial'] in ('07df8b7f','a41a2d30')]
adapters=[r for r in rows if r['trial'] not in ('07df8b7f','a41a2d30')]
out={'rows':rows,'summary':{'bare':agg(bare),'adapter_arms':agg(adapters),
     'all':agg(rows)},'note':'independent_markers = presence of random/product/itertools/enumerate in harness text'}
pathlib.Path('trials/logic-fork/traj320_cross_run_stats.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps(out['summary'],indent=1))
print('legs total',len(rows))
for r in rows: print(r['trial'],r['leg'][:26],r['steps'],r['finish'],r['tok'],r['independent_markers'])
