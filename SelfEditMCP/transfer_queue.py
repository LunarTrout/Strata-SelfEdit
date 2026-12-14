"""Advance the existing promotion protocol. No changes to graders, leaders or bindings."""
import sys,json,msvcrt
from pathlib import Path
import evolution as e
import arc_trials as arc
g=e.g
ROOT=e.ROOT
GOALS=Path.home()/'.pi/agent/goals'
CONFIG=e.STORE/'queue-owner.json'
def queue(leader):
    seen={}
    for path in ROOT.glob('trials/*.json'):
        if len(path.stem)!=24:continue
        sub=g.load(path)
        if sub.get('target_parent')!=leader['adapter_id'] or not sub.get('adapter_id') or (sub.get('bundle') or {}).get('promotion')!='capability':continue
        state=path.with_suffix('')/'state.json'
        if state.exists():
            d=g.load(state)
            loss=any(r.get('verdict')=='loss' for r in d.get('cases',[]))
            seen[sub['adapter_id']]=(path.stem,d['status'],d.get('published',False),loss)
    pool=e.eligible(list(e.history(leader)))
    pool.sort(key=lambda r:(ROOT/'trials'/r['trial']/'result.json').stat().st_mtime)
    out={}
    for rec in pool:
        aid=rec['adapter']
        tid,status,accepted,loss=seen.get(aid,(None,'ready',False,False))
        out.setdefault(aid,dict(adapter=aid,local=rec['trial'],transfer=tid,status=status,published=accepted,loss=loss))
    return list(out.values())
def packet(item,leader):
    aid=item['adapter'];tid=item['local']
    g.evidence(ROOT,tid,aid,leader['adapter_id'],leader['trial_runtime'])
    _,sub=e.c.iteration.trial(tid)
    src={r['family'] for r in g.records(sub) if not r.get('regression')}
    e.require(len(src)==1 and src <= {'ARC-AGI-2','BBEH'},'Need independent source-family bank for this protocol')
    seen=g.exposures(ROOT,'')
    def unused(x):return g.key(x) not in seen and g.source_key(x) not in seen
    # Stable, outcome-blind assignment by frozen adapter id. Do not rank by label.
    order=lambda k:g.digest(['cross-v2',aid,str(k)])
    grid=next(x for x in (arc.make('evaluation',f.stem,30000) for f in sorted((arc.DATA/'evaluation').glob('*.json'),key=lambda f:order(f.stem))) if unused(x))
    task='bbeh_multistep_arithmetic'
    file=ROOT/'bench/raw/bbeh'/(task+'.json')
    revision=e.hashlib.sha256(file.read_bytes()).hexdigest()
    examples=g.load(file)['examples']
    for i in sorted(range(len(examples)),key=order):
        row=examples[i]
        x=dict(id='arithmetic-'+str(i),family='BBEH',held_out=True,fresh_replay=True,
            source=dict(dataset='BBEH',revision=revision,id=task+'-'+str(i),grader='exact_answer',
                        url='https://github.com/google-deepmind/bbeh/blob/main/bbeh/benchmark_tasks/'+task+'/task.json'),
            driver=dict(id='prompt',version='1'),graders=[dict(id='exact_answer',version='1')],
            input=dict(prompt=row['input']+'\nReturn ONLY the signed decimal integer as plain text, with ASCII minus for negative numbers. No prose, calculation, units or Markdown.'),oracle=dict(answer=str(row['target'])),max_tokens=8192,reasoning_effort='max')
        if unused(x):break
    else:raise ValueError('BBEH exhausted')
    controls=[dict(r,reasoning_effort='max',fresh_replay=True) for r in g.load(ROOT/'trials/regressions/core.json')['cases']]
    b=dict(promotion='capability',min_wins=2,reasoning_effort='max',max_tokens=30000,
           experiment=dict(local_trial=tid,source_family=next(iter(src)),protocol='cross-v2'),
           groups=[dict(id='cross',cases=controls+[x,grid])],budget=dict(max_total_tokens=600000))
    s=dict(bundle=b,adapter_id=aid,target_parent=leader['adapter_id'])
    cases=list(g.records(s))
    g.validate_design(cases)
    g.preflight(ROOT,'',s,cases,g.load(ROOT/'adapters'/(aid+'.json')),leader['trial_runtime'])
    return b
def owner():
    key=g.load(CONFIG)['goal']
    e.require(len(key)==64 and all(k in '0123456789abcdef' for k in key),'Bad subscriber')
    p=GOALS/(key+'.json');d=g.load(p)
    e.require(d.get('selfEditCycle') and d['status']=='active','Subscriber paused')
    return p,d
def subscribe(tid):
    p,d=owner()
    d['trials']=list(dict.fromkeys((d.get('trials') or [])+[tid]))
    e.c.r.write_json(p,d)
    e.require(tid in g.load(p)['trials'],'Missing subscription')
def advance(dry=False,*,verify_owner=None,notify=None):
    verify_owner=verify_owner or owner
    notify=notify or subscribe
    leader,server,_=e.live()
    q=queue(leader)
    for r in q:
        if r['status'] in ('queued','running'):
            if not dry:notify(r['transfer'])
            return r
        if r['status']=='invalid':raise ValueError('Inspect invalid transfer before proceeding: '+r['transfer'])
    item=next((x for x in q if x['status']=='ready'),None)
    if not item:return dict(status='empty')
    verify_owner()
    b=packet(item,leader)
    server.validate_bundle(b)
    if dry:return dict(item,validated=True)
    e.require(g.load(ROOT/'leader.json')==leader,'Changed leader')
    result=server.submit_trial(adapter_id=item['adapter'],parent_id=leader['adapter_id'],trial_bundle=b,run_id='cross-v2-'+item['local'])
    notify(result['trial_id'])
    return dict(item,transfer=result['trial_id'],status=result['status'])
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='status':print(json.dumps(queue(g.load(ROOT/'leader.json')),indent=1))
    elif cmd in ('check','next'):
        with (e.STORE/'submission.lock').open('a+b') as handle:
            handle.seek(0)
            msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
            print(json.dumps(advance(cmd=='check')))


def priority(leader,records,plan,bundle):
    if not CONFIG.exists() or not bundle.get('groups'):return
    results=queue(leader)
    blocked={r['adapter'] for r in results if r.get('loss')}
    for child in e.variants(plan):
        e.require(not blocked.intersection(child.get('from',[])),'Transfer loss. Do not inherit this candidate.')
    outstanding=[r for r in results if r['status'] in ('ready','queued','running','invalid')]
    if outstanding:
        raise ValueError('Transfer first. Run python transfer_queue.py next. Do not retry mutations while transfer is pending: '+str(outstanding[0]))
    # Changing the calibration task does not refresh the data used to derive the edit.
    def bank_ids(p):
        return frozenset(g.load(ROOT/'trials'/tid/'preaction-tile.json')['source_id'] for tid in p.get('captures',[]))
    bank=bank_ids(plan)
    if bank:
        spent=sum(1 for r in records if not r.get('repeat_of') and bank_ids(r.get('plan',{}))==bank)
        e.require(spent+len(e.variants(plan))<=8,'Capture bank exhausted. Read TRANSFER.md section 6. Collect a new aligned source or derive a genuinely new independent proposal.')
    def targets(b):
        return {g.source_key(x) for x in g.records(dict(bundle=b)) if not x.get('regression')}
    current=targets(bundle)
    hits=0
    for rec in records:
        if rec.get('repeat_of'):continue
        _,sub=e.c.iteration.trial(rec['trial'])
        if current & targets(sub['bundle']):hits+=1
    # One exploratory panel and one independent follow-up panel per development source.
    # Limit discovery expenditure, never reinterpret a failed grade.
    if hits+len(e.variants(plan))>8:
        raise ValueError('Development source exhausted for this leader. Choose another public source. Do not relabel or repeat the same checkpoint.')
