import json,pathlib,collections
root=pathlib.Path('trials')
cnt=collections.defaultdict(lambda: collections.Counter())
for p in sorted(root.glob('*/result.json')):
    try: r=json.loads(p.read_text(encoding='utf-8-sig'))
    except Exception: continue
    for row in (r.get('pairs') or []):
        case=row.get('case'); v=row.get('verdict')
        base=row.get('base') or {}
        if not isinstance(base,dict): continue
        cnt[case]['n']+=1
        if v in ('win',): cnt[case]['base_fail']+=1
        elif v=='loss': cnt[case]['base_pass']+=1
        elif v=='tie': cnt[case]['both_same']+=1
        elif v=='both_failed': cnt[case]['both_fail']+=1
        elif v=='both_passed': cnt[case]['both_pass']+=1
rows=[]
for case,c in cnt.items():
    n=c['n']
    bf=c['base_fail']; bp=c['base_pass']; bsame=c['both_same']; bpass=c['both_pass']; bfail=c['both_fail']
    known=bf+bp+bsame+bpass+bfail
    rate=(bf+bsame*0)/max(1,known) if known else None
    rows.append({'case':case,'pairs':n,'known':known,'base_failed':bf,'base_passed':bp,'tie':bsame,'both_passed':bpass,'both_failed':bfail})
sel=[r for r in rows if r['known']>=3 and 0.25<=(r['base_failed']+0.5*r['tie'])/r['known']<=0.75]
sel.sort(key=lambda r:-r['known'])
out=pathlib.Path('trials/logic-fork/traj320_case_instability.json')
out.write_text(json.dumps({'top':sel[:15],'total_cases':len(rows)},ensure_ascii=False,indent=1),encoding='utf-8')
print('cases with >=3 known pairs:',sum(1 for r in rows if r['known']>=3))
for r in sel[:12]: print(r)
