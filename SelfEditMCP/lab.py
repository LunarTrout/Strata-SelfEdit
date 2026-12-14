import transfer_queue as q
from transfer_queue import e,g,ROOT,arc
import json,time,sys,msvcrt
D=e.STORE/'lab'
D.mkdir(exist_ok=True)
log=D/'events.jsonl'
def emit(**event):
    with log.open('a',encoding='utf8') as f:f.write(json.dumps(dict(time=time.time(),**event),ensure_ascii=False)+'\n')
    print(event,flush=True)
def events():
    return [json.loads(l) for l in log.read_text(encoding='utf8').splitlines()] if log.exists() else []
def require_idle_editor():
    if not q.CONFIG.exists():return
    key=g.load(q.CONFIG)['goal']
    path=q.GOALS/(key+'.json')
    if path.exists() and g.load(path).get('status')=='active':
        raise SystemExit('Interactive Pi goal owns SelfEdit. No background inference.')
def check():
    if (D/'pause').exists():raise SystemExit('paused')
    require_idle_editor()
    leader,server,slots=e.live()
    e.require(leader==g.load(D/'anchor.json'),'Leader changed outside verified transfer')
    return leader,server,slots
def measure(t):
    folder=ROOT/'trials'/t
    out=[]
    for f in sorted(folder.glob('*.base.json')):
        x=g.load(f)
        if not x.get('adapter_ok') or x.get('cached') or x.get('error'):continue
        n=x['usage']['completion_tokens']
        cut=x.get('finish')=='length' or bool(x.get('budget_wall'))
        out.append(dict(case=f.name.split('.')[0],tokens=n,cut=cut,
                        artifact='answer.json' in x.get('files',{}),finish=x.get('finish')))
    return out

def budget(samples,retry_floor=0):
    # Right-censored episodes require headroom for at least one more tool turn.
    import math
    demand=sorted(x['tokens']+(8192 if x['cut'] else 0) for x in samples if x['case']!='protected')
    p90=demand[math.ceil(.9*len(demand))-1] if demand else 0
    return min(30000,max(12000,retry_floor,1024*math.ceil(p90/1024)))

def recent(leader):
    for v in events():
        if 'probe' not in v or v['parent']!=leader['adapter_id']:continue
        f=ROOT/'trials'/v['probe']/'result.json'
        if not f.exists():continue
        d=g.load(f)
        if d['summary'].get('identity',{}).get('trial_runtime')!=leader.get('trial_runtime'):continue
        yield v,measure(v['probe']),{r['case']:r['verdict'] for r in d.get('baseline',[])}

def retry_candidate(history):
    for v,rows,labels in reversed(history):
        if sum(u['target']==v['target'] for u,_,_ in history)!=1:continue
        if labels.get('protected')!='pass' or len(rows)!=3:continue
        target=[x for x in rows if x['case']!='protected']
        if not any(x['cut'] for x in target):continue
        if not any(x['finish']=='stop' and not x['cut'] and labels.get(x['case'])=='fail' for x in target):continue
        old=v.get('limit',12000)
        if old<30000:return v,min(30000,old+8192)

def probe(target,control,retry_floor=0):
    leader,s,_=check()
    e.require(target!=control,'duplicate')
    samples=[x for _,rows,_ in list(recent(leader))[-12:] for x in rows]
    limit=budget(samples,retry_floor)
    rows=[dict(arc.make('training',target,limit),id='probe-'+str(i),regression=False) for i in range(2)]
    rows.append(dict(arc.make('training',control,limit),id='protected',regression=True))
    for row in rows:
        row['input']['task']+=' Verify your solution before submitting. Once the final answer.json is written, respond only with Done. Do not write notes or repeat the solution in chat.'
        row['input']['step_tokens']=min(12000,limit)
    b=dict(promotion='diagnostic',reasoning_effort='max',max_tokens=limit,groups=[dict(id='matched',cases=rows)],budget=dict(max_total_tokens=6*(limit+60000)))
    g.validate_design(rows)
    s.validate_bundle(b)
    r=s.baseline_trial(trial_bundle=b,parent_id=leader['adapter_id'],run_id='lab-'+g.digest([leader,b])[:18])
    emit(probe=r['trial_id'],limit=limit,retry=bool(retry_floor),target=target,control=control,parent=leader['adapter_id'])
    return r['trial_id']

def wait(t):
    path=ROOT/'trials'/t/'state.json'
    for _ in range(3600):
        s=g.load(path)
        if s['status'] not in ('running','queued'):
            emit(done=t,status=s['status'],results=[(r['case'],r['verdict']) for r in s['cases'] if 'verdict' in r])
            return s
        time.sleep(3)
    raise TimeoutError(t)

def available(leader):
    import itertools
    hist=list(e.history(leader))
    old={g.source_key(x) for r in hist for x in g.records(e.c.iteration.trial(r['trial'])[1]) if not x.get('regression')}
    valid=[]
    for p in ROOT.glob('trials/*/preaction-tile.json'):
        t=p.parent.name
        try:
            data=g.load(p)
            if data.get('parent')==leader['adapter_id'] and data['runtime']==leader['trial_runtime'] and e.c.mine(t)['fit_ready'] and e.inspect(t)['step']:valid.append(t)
        except (KeyError,ValueError,IndexError):continue
    for ev in reversed(events()):
        if 'probe' not in ev or ev['parent']!=leader['adapter_id']:continue
        t=ev['probe']
        try:b,_=e.calibration(t,leader)
        except (ValueError,KeyError):continue
        ids={g.source_key(x) for x in g.records(dict(bundle=b))}
        if sum(r['plan']['calibration']==t for r in hist)>=4:continue
        for pair in itertools.combinations(valid,2):
            try:bank=e.get_bank(pair,leader)
            except (ValueError,IndexError,KeyError):continue
            sources={x['source_id'] for x in bank}
            if ids & sources:continue
            if sum({g.load(ROOT/'trials'/z/'preaction-tile.json')['source_id'] for z in r['plan'].get('captures',[])}==sources for r in hist)>=8:continue
            return t,list(pair)
def scout(process_only=False):
    from paired_states import collect
    leader,_,_=check()
    for ev in events():
        if 'probe' not in ev or ev['parent']!=leader['adapter_id']:continue
        t=ev['probe']
        if any(x.get('processed')==t for x in events()):continue
        state=wait(t)
        check()
        if state['status']=='baseline' and e.c.mine(t)['fit_ready'] and e.inspect(t)['step']:
            emit(capture=t,mode=e.inspect(t)['mode'])
            try:
                collect(t,leader['adapter_id'] or '032c1194f04bd8133ef6f31c',str(ROOT.parent/'models/qwen4/pack-swift-gsq-rco-iq3xxs/tokenizer'))
            except ValueError as exc:
                if not any(z in str(exc) for z in ('8192','beyond diagnostic window','No supported action')):raise
                emit(skipped=t,reason=str(exc))
        try:e.calibration(t,leader)
        except ValueError as exc:emit(processed=t,excluded=str(exc),legs=measure(t))
        else:emit(processed=t,calibrated=True)
    if process_only:return
    history=list(recent(leader))
    retry=retry_candidate(history)
    if retry and not history[-1][0].get('retry'):
        v,floor=retry
        return probe(v['target'],v['control'],floor)
    used={ev.get('target') for ev in events()}
    past=list(e.history(leader))
    used.update(x['source']['id'] for r in past for x in g.records(e.c.iteration.trial(r['trial'])[1]))
    # Rank by previous actual mixed outcomes first, then failures, then unseen.
    scores={}
    for p in ROOT.glob('trials/*/result.json'):
        d=g.load(p)
        if not d.get('baseline') or d.get('summary',{}).get('identity',{}).get('trial_runtime')!=leader['trial_runtime']:continue
        _,sub=e.c.iteration.trial(p.parent.name)
        if sub.get('target_parent')!=leader['adapter_id']:continue
        by={x['case']:x for x in g.records(sub)}
        for r in d['baseline']:
            x=by[r['case']]
            if r.get('base',{}).get('cached'):continue
            leg=p.parent/(r['case']+'.base.json')
            if not leg.exists() or g.load(leg).get('finish')!='stop':continue
            if '/training/' in (x.get('source') or {}).get('url','') and not x.get('held_out') and r['verdict'] in ('pass','fail'):
                scores.setdefault(x['source']['id'],[]).append(r['verdict'])
    controls=[k for k,v in scores.items() if 'pass' in v and 'fail' not in v]
    control=max(controls,key=lambda k:scores[k].count('pass'),default='0b17323b')
    targets=[p.stem for p in sorted((arc.DATA/'training').glob('*.json')) if p.stem not in used|{control} and p.stem not in controls]
    targets.sort(key=lambda k:-len(set(scores.get(k,[]))) if len(used)%2==0 else -scores.get(k,[]).count('fail'))
    # One independent repeat when BOTH clean failures were discarded only because the control failed.
    attempts=[v for v in events() if 'probe' in v and v['parent']==leader['adapter_id']]
    for v in reversed(attempts):
        if v['control']==control or sum(u['target']==v['target'] for u in attempts)!=1:continue
        folder=ROOT/'trials'/v['probe']
        if not (folder/'result.json').exists():continue
        result=g.load(folder/'result.json')
        if result['summary']['identity'].get('trial_runtime')!=leader['trial_runtime']:continue
        labels={r['case']:r['verdict'] for r in result.get('baseline',[])}
        if labels=={'probe-0':'fail','probe-1':'fail','protected':'fail'} and all(g.load(folder/(k+'.base.json')).get('finish')=='stop' for k in labels):
            return probe(v['target'],control)
    probe(targets[0],control)



