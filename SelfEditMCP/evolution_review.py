"""Read actual paired outcomes, keeping controls and repeat samples separate."""
from collections import Counter
import evolution as e
g=e.g
def difference(base,candidate):
    from decision_audit import classify
    a,b=base.get('files',{}),candidate.get('files',{})
    changed=[p for p in set(a)|set(b) if a.get(p)!=b.get(p)]
    if not changed:return 'unchanged_files' if a or b else 'no_file_evidence'
    if len(changed)!=1:return 'multiple_files_changed'
    p=changed[0]
    if p not in a or p not in b:return 'artifact_presence'
    return classify(a[p],b[p])

def summarize(rec):
    folder,sub=e.c.iteration.trial(rec['trial'])
    cases={x['case']:x for x in g.records(sub)}
    src=lambda x:(x.get('source') or {}).get('id')
    targets={g.source_key(x):src(x) for x in cases.values() if not x.get('regression')}
    result=dict(adapter=rec['adapter'],trial=rec['trial'],outcome=rec['outcome'],targets=list(targets.values()),
                sites={layer:g.load(e.ROOT/path)['rank'] for layer,path in rec['genes'].items()},
                repeat_of=rec.get('repeat_of'),target=Counter(),control=Counter(),abstain=[],can_confirm=False)
    result.update(changes={},capture_overlap=[],external_provenance=any('proposal' in op for op in rec['child'].get('edits',[])))
    if rec['outcome'] in ('invalid','pending'):return result
    for row in g.load(folder/'result.json')['pairs']:
        name=row['case'];x=cases[name]
        usable=row['params']['reasoning_effort']=='max'
        legs=[]
        for side in ('base','candidate'):
            leg=g.load(e.c.r.leg_artifact(folder,name,side))
            legs.append(leg)
            usable=usable and leg.get('adapter_ok') and leg.get('finish')=='stop' and not row[side].get('cached') and not any(leg.get(k) for k in ('cached','error','budget_wall','truncated','contract_budget_exhausted'))
        if not usable:
            result['abstain'].append(name)
            continue
        verdict=row['verdict']
        if not x.get('regression'):
            result['changes'][name]=dict(verdict=verdict,delta=difference(*legs),tokens=[l.get('usage',{}).get('completion_tokens') for l in legs],steps=[len(l.get('events',[])) for l in legs])
        if verdict=='win' and row['reason']!='candidate passed, base failed':verdict='other_win'
        result['control' if x.get('regression') else 'target'][verdict]+=1
    result['can_confirm']=bool(not rec.get('repeat_of') and rec['outcome']=='unconfirmed' and result['target']['win'] and not result['abstain'] and result['control']['tie'] and not result['target']['loss'])
    return result

def review(leader):
    records=list(e.history(leader))
    rows=[summarize(r) for r in records]
    seen=Counter(g.branch(g.load(e.ROOT/'adapters'/(r['adapter']+'.json'))) for r in records)
    for r,x in zip(records,rows):
        if seen[g.branch(g.load(e.ROOT/'adapters'/(r['adapter']+'.json')))]!=1:x['can_confirm']=False
    ids=set();train=set();patterns=Counter()
    for r,x in zip(records,rows):
        _,s=e.c.iteration.trial(r['trial'])
        ids.update(g.source_key(z) for z in g.records(s) if not z.get('regression'))
        used=set()
        for tid in r['plan'].get('captures',[]):
            used.add(g.load(e.ROOT/'trials'/tid/'preaction-tile.json')['source_id'])
        train.update(used)
        x['capture_overlap']=sorted({z['source']['id'] for z in g.records(s) if g.source_key(z) in used})
        x['comparison_group']=r['packet'][:12]
        patterns[tuple(sorted(x['sites'].values()))]+=1
    return dict(unique_target_sources=len(ids),unique_direct_capture_sources=len(train),
                overlaps=len(ids&train),rank_patterns={str(k):n for k,n in patterns.items()},
                exact_repeat_options=[x['trial'] for x in rows if x['can_confirm']],runs=rows,
                scope='Development only. Counts are attempts, not independent tasks. A loss excludes this candidate, not its layer.')
def confirm(tid):
    import msvcrt
    with (e.STORE/'submission.lock').open('a+b') as handle:
        handle.seek(0)
        msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        return _confirm(tid)
def _confirm(tid):
    leader,server,_=e.live()
    dest=e.STORE/(g.digest(['confirm-v1',leader,tid])+'.child.json')
    if dest.exists():return dict(already_submitted=g.load(dest)['trial'])
    e.require(tid in review(leader)['exact_repeat_options'],'Only one repeat of an unconfirmed clean win with passing control')
    orig=next(r for r in e.history(leader) if r['trial']==tid)
    b,digest=e.calibration(orig['plan']['calibration'],leader)
    folder,sub=e.c.iteration.trial(tid)
    e.require(sub['bundle']==b and orig['packet']==digest and sub['adapter_id']==orig['adapter'],'Frozen packet changed')
    adapter=server.load('adapters',orig['adapter'])
    e.require(adapter.get('parent')==leader['adapter_id'],'Parent changed')
    g.preflight(e.ROOT,'',sub,list(g.records(sub)),adapter,leader['trial_runtime'])
    fresh=server.submit_trial(adapter_id=orig['adapter'],trial_bundle=b,run_id='confirm-'+tid,parent_id=leader['adapter_id'])
    e.require(fresh['trial_id']!=tid,'Repeat did not create an independent trial')
    obj={k:orig[k] for k in ('leader','packet','adapter','genes','ancestors','operator','plan','child')}
    obj.update(trial=fresh['trial_id'],repeat_of=tid)
    e.c.r.write_json(dest,obj)
    return dict(adapter=orig['adapter'],repeat_of=tid,trial=obj['trial'])

