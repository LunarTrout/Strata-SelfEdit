"""Bounded evolutionary experiments. No editor mutation, no publishing."""
import json,sys,os,time,math,random,hashlib
import numpy as np
from pathlib import Path
import contrast_cycle as c
from state_screen import snapshot
from decision_audit import inspect
from urllib.request import urlopen
g=c.g
ROOT=g.ROOT
STORE=ROOT/'trials'/'evolution'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def live():
    leader=g.load(ROOT/'leader.json')
    os.environ['STRATA_SELFEDIT_NATIVE']=str(ROOT.parent/'models/qwen4'/leader['trunk'])
    import server
    def get(path):
        with urlopen(server.TRIAL_SERVER+path,timeout=6) as f:return json.load(f)
    require(server.MODEL.name==leader['trunk'] and get('/v1/status')['trial_runtime']==leader['trial_runtime'],'Stale runtime')
    return leader,server,get('/v1/adapter-leases/capabilities')['factored_slots']
def calibration(tid,leader):
    require(isinstance(tid,str) and len(tid)==24,'calibration is the 24-character baseline trial ID passed to check. Do not use the 64-character bundle hash.')
    folder,sub=c.iteration.trial(tid)
    require(sub['kind']=='baseline_submission' and sub.get('target_parent')==leader['adapter_id'],'Wrong baseline')
    b=sub['bundle']
    require(b.get('promotion')=='diagnostic' and not sub.get('case_files'),'Require inline diagnostic')
    state=g.load(folder/'state.json')
    require(state.get('status')=='baseline',str((state.get('summary') or {}).get('stop_reason') or state.get('error') or state.get('status')))
    require(not (b.get('experiment') or {}).get('roles'),'Hinted branches are not autonomous fitness tests')
    rows={x['case']:x for x in g.records(sub)}
    require(not any(x.get('diagnostic_role') in ('intervention','control') for x in rows.values()),'Do not evolve on coached answers')
    targets=[g.digest([x['input'],x['driver'],x['graders'],x['oracle']]) for x in rows.values() if not x.get('regression')]
    require(targets and max(targets.count(k) for k in targets)>=2,'Require a repeated target')
    g.validate_design(list(rows.values()))
    require(all(x.get('fresh_replay') and g.source_key(x) and not x.get('held_out') and x.get('graders') and all(z['id'] in ('workspace_tests','python_tests','exact_answer') for z in x['graders']) for x in rows.values()),'Require sourced fresh development cases and strict checks')
    d=g.load(folder/'result.json')
    require(d['summary']['identity']['trial_runtime']==leader['trial_runtime'],'Calibration runtime changed')
    require(set(rows)=={r['case'] for r in d['baseline']},'Incomplete baseline')
    for r in d['baseline']:
        x=rows[r['case']];leg=g.load(c.r.leg_artifact(folder,r['case'],'base'))
        require(r['params']['reasoning_effort']=='max' and leg.get('adapter_ok') and leg.get('finish')=='stop' and not any(leg.get(k) for k in ('cached','error','budget_wall','truncated','contract_budget_exhausted')),'Inconclusive baseline')
        require(r['verdict']==('pass' if x.get('regression') else 'fail'),'Need reproducible parent failure and passing controls')
    require(any(x.get('regression') for x in rows.values()) and any(not x.get('regression') for x in rows.values()),'Missing target/control')
    return b,sub['bundle_sha256']
def get_bank(tids,leader):
    parent=leader['adapter_id']
    bank=[]
    for tid in tids:
        p,_=c.iteration.trial(tid)
        d=g.load(p/'preaction-tile.json');diag=inspect(tid)
        require(d['trial_id']==tid and d['runtime']==leader['trial_runtime'] and d['source_id']==diag['task'] and diag.get('step'),'Wrong capture')
        require(d.get('parent')==parent,'Wrong capture parent')
        if parent:
            require(c.mine(tid)['fit_ready'],'Unverified edited contrast')
            for branch in d['branches'].values():
                for folder in {Path(f).parent for f in branch['files'].values()}:
                    require(g.load(folder/'result.json').get('capture_proofs')==[[parent,leader['trial_runtime']]]*3,'Unverified parent activations')
        pair=c.mine(tid)['matched'][0]
        for k in ('source','donor'):
            b=d['branches'][k]
            require(b['case']==pair[k] and b.get('target_path')==diag['path'],'Use aligned writes')
        bank.append(d)
    require(len({inspect(t)['mode'] for t in tids})==1,'Do not mix format, delivery and content errors. See python evolution.py sources')
    require(len({x['source_id'] for x in bank})==len(tids)>=2,'Use at least two different tasks')
    return bank
def factors(bank,layer,rank,rate,seed,method='blend', *, target_order=None):
    # Blend measured directions, suppress movement on protected and successful states.
    label='L'+str(layer)
    x=[];y=[];guards=[]
    for d in bank:
        a,b=snapshot(d,'source',label);u,v=snapshot(d,'donor',label);w,_=snapshot(d,'protected',label)
        x.append(a);y.append(np.asarray(v,dtype=float)-np.asarray(b,dtype=float));guards.extend([u,w])
    x=np.asarray(x,float);y=np.asarray(y,float);guards=np.asarray(guards,float)
    if target_order is not None:
        require(sorted(target_order)==list(range(len(y))),"Invalid permutation")
        y=y[list(target_order)]
    require(all(np.isfinite(t).all() for t in (x,y,guards)), "Nonfinite training data")
    rng=np.random.default_rng(seed)
    # Orthogonal projection in the small row span, never a dense model matrix.
    def project(z):return z-(z@guards.T)@np.linalg.pinv(guards@guards.T)@guards
    z=project(x)
    require(rank<=np.linalg.matrix_rank(z),'Insufficient independent states')
    require(type(rank) is int and rank>0,'Need positive rank')
    if method=='blend':
        weights=rng.dirichlet(np.ones(len(x)),rank)
        left=weights@y
        right=weights@z
        norm=np.linalg.norm(right,axis=1)
        require(min(norm)>0,'Degenerate direction')
        right=right/norm[:,None]
    elif method=='ridge':
        # Reduced output basis and regularized dual regression in protected span.
        _,s,v=np.linalg.svd(y,full_matrices=False)
        require(s[rank-1]>s[0]*np.finfo(float).eps*max(y.shape),'Dependent output directions')
        left=v[:rank]
        gram=z@z.T
        penalty=np.trace(gram)/len(z)
        right=np.linalg.solve(gram+penalty*np.eye(len(z)),y@left.T).T@z
    else:raise ValueError('method must be blend or ridge')
    pred=(x@right.T)@left
    require(np.linalg.norm(pred)>0 and np.isfinite(pred).all(),'Invalid mutation')
    left*=rate*np.linalg.norm(y)/np.linalg.norm(pred)
    return left,right
def freeze(layer,left,right,slot):
    require(len(left)==len(right) and 0<len(left)<=slot['rank'],'Rank exceeds live slot')
    require(left.shape[1]==slot['output_dim'] and right.shape[1]==slot['input_dim'],'Shape mismatch')
    require(np.isfinite(left).all() and np.isfinite(right).all(),'Nonfinite factors')
    op={'qsa':'attn_output','gdn':'ssm_out'}[slot['kind']]
    proposal=dict(tensor=f'blk.{layer}.{op}.weight',rank=len(left),lefts=left.tolist(),rights=right.tolist())
    file=STORE/(g.digest(proposal)+'.proposal.json')
    if not file.exists():c.r.write_json(file,proposal)
    return str(file.relative_to(ROOT))
def history(leader):
    for p in sorted(STORE.glob('*.child.json')):
        rec=g.load(p)
        if rec['leader']!=leader:continue
        tid=rec.get('trial')
        if not tid:continue
        folder,sub=c.iteration.trial(tid)
        require(sub['adapter_id']==rec['adapter'] and sub['bundle_sha256']==rec['packet'] and sub['target_parent']==leader['adapter_id'],'Lineage mismatch')
        state=g.load(folder/'state.json')
        rec.update(status=state['status'],outcome='pending',reason=state.get('error') or (state.get('summary') or {}).get('stop_reason'))
        if state['status'] in ('queued','running'):yield rec;continue
        rec['outcome']='invalid'
        if (folder/'result.json').exists():
            d=g.load(folder/'result.json');pairs=d.get('pairs',[])
            if d['summary'].get('identity',{}).get('trial_runtime')!=leader['trial_runtime']:continue
            rec['counts']=dict(c.iteration.Counter(x['verdict'] for x in pairs))
            if rec['counts'].get('loss'):rec['outcome']='harm'
            elif pairs and all(x['verdict'] in ('win','tie','both_failed') for x in pairs):
                rec['outcome']='unconfirmed'
                try:g.evidence(ROOT,tid,rec['adapter'],leader['adapter_id'],leader['trial_runtime'])
                except ValueError:pass
                else:
                    if state['status']=='passed' and len(pairs)==len(list(g.records(sub))):rec['outcome']='local_only'
        yield rec
def eligible(records):
    banned={gene for r in records if r['outcome']=='harm' for gene in r['genes'].values()}
    def independent(r):
        if r.get('plan',{}).get('scope')=='within_source':return False
        ids=r.get('plan',{}).get('captures',[])
        if not ids:return True
        used={g.load(ROOT/'trials'/tid/'preaction-tile.json')['source_id'] for tid in ids}
        _,sub=c.iteration.trial(r['trial'])
        return not any(g.source_key(x) in used for x in g.records(sub))
    return [r for r in records if r['outcome']=='local_only' and independent(r) and not banned.intersection(r['genes'].values())]
def spawn(plan,preview=False):
    import msvcrt
    STORE.mkdir(exist_ok=True,parents=True)
    with (STORE/'submission.lock').open('a+b') as handle:
        handle.seek(0)
        msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        return _spawn(plan,preview)
def variants(plan):
    mode=plan.get('design','direct')
    if mode=='direct':return plan['children']
    require(mode=='ablation' and len(plan['children'])==1,'ablation requires one two-site child')
    child=plan['children'][0]
    ops=child['edits']
    require(len(ops)==2 and len({op['layer'] for op in ops})==2 and not child.get('from') and not child.get('remove'),'Use two distinct new sites')
    predictions=plan['predictions']
    require(len({predictions[k].strip() for k in ('A','B','AB') if predictions[k].strip()})==3,'Predict each arm separately')
    return [dict(child,operator=child['operator']+'-'+key,edits=edits,prediction=predictions[key]) for key,edits in [('A',ops[:1]),('B',ops[1:]),('AB',ops)]]

def _spawn(plan,preview=False):
    leader,server,slots=live()
    bundle,packet=calibration(plan['calibration'],leader)
    require(plan.get('question','').strip() and plan.get('falsifier','').strip(),'Give a research question and falsification criterion')
    require(1<=len(plan['children'])<=4,'Batch size 1..4')
    records=list(history(leader))
    if not preview and records:
        from transfer_queue import priority
        priority(leader,records,plan,bundle)
    pool={r['adapter']:r for r in eligible(records)}
    bank=get_bank(plan['captures'],leader) if plan.get('captures') else []
    parent=leader['adapter_id']
    inherited={}
    if parent:inherited={str(x['layer']):x for x in server.load('adapters',parent).get('components',[])}
    used={d['source_id'] for d in bank}
    overlap=[x['source']['id'] for x in g.records({'bundle':bundle}) if g.source_key(x) in used] if used else []
    require(not overlap or plan.get('scope')=='within_source','Capture overlap '+str(sorted(set(overlap)))+'. Choose independent sources or explicitly mark scope=within_source for local diagnosis only.')
    children=variants(plan)
    if not preview and len(children)>1:_spawn(plan,True)
    for child in children:
        require(live()[0]==leader,'Leader changed')
        genes={}
        ancestors=child.get('from',[])
        for aid in ancestors:
            require(aid in pool,'Only clean local survivors of same leader')
            for k,v in pool[aid]['genes'].items():
                require(k not in genes or genes[k]==v,'Conflicting component; select one ancestor')
                genes[k]=v
        for layer in child.get('remove',[]):del genes[str(layer)]
        seed=child['seed']
        require(type(seed) is int and seed>=0 and child.get('prediction','').strip() and child.get('hypothesis','').strip(),'Provide seed, hypothesis and observable prediction')
        for op in child.get('edits',[]):
            k=str(op['layer']);slot=slots[k]
            if 'proposal' in op:
                path=(ROOT/op['proposal']).resolve()
                require(path.is_relative_to(ROOT) and path.stat().st_size<=4194304,'Invalid proposal')
                d=g.load(path)
                op_name={'qsa':'attn_output','gdn':'ssm_out'}[slot['kind']]
                require(d['tensor']==f'blk.{k}.{op_name}.weight','Wrong proposal site')
                left,right=np.asarray(d['lefts'],float),np.asarray(d['rights'],float)
            else:
                require(bank and 0<op['rate']<=1,'Supply a proposal OR set top-level captures to two aligned trial IDs from python evolution.py sources and rate in (0,1]. check returns a bundle hash, not a trial ID.')
                left,right=factors(bank,int(k),op['rank'],op['rate'],seed,op.get('method','blend'))
            if k in genes and op.get('extend'):
                prior=g.load(ROOT/genes[k])
                left=np.vstack((prior['lefts'],left));right=np.vstack((prior['rights'],right))
            genes[k]=freeze(int(k),left,right,slot)
        require(genes,'Empty genome')
        for k,path in genes.items():
            d=g.load(ROOT/path)
            require(g.digest(d)==Path(path).name.split('.')[0],'Proposal changed')
            require(d['rank']+inherited.get(k,{}).get('rank',0)<=slots[k]['rank'],'Parent plus child exceeds live rank')
        op_name=child['operator']
        name=g.digest([leader,packet,genes])
        dest=STORE/(name+'.child.json')
        if dest.exists():
            print('already recorded',g.load(dest)['trial']);continue
        require(not any(r['outcome']=='harm' and set(genes.values()).intersection(r['genes'].values()) for r in records),'Harmful component')
        if preview:
            print(json.dumps(dict(preview=True,operator=op_name,genes=genes,ancestors=ancestors,packet=packet,overlap=overlap)))
            continue
        adapter=server.pack_factored_adapter([dict(proposal=v) for k,v in sorted(genes.items())],child['hypothesis'],parent=parent)['adapter_id']
        if plan.get('frozen'):
            require(adapter==plan['frozen'],'Frozen adapter identity changed before submission')
        rec=dict(leader=leader,packet=packet,adapter=adapter,genes=genes,ancestors=ancestors,operator=op_name,plan=plan,child=child)
        trial=server.submit_trial(adapter_id=adapter,trial_bundle=bundle,run_id='evo-'+name[:18],parent_id=parent)
        rec['trial']=trial['trial_id']
        c.r.write_json(dest,rec)
        print(adapter,rec['trial'],trial['status'],flush=True)
def wait_for_trial(tid):
    require(len(tid)==24 and all(k in '0123456789abcdef' for k in tid),'Invalid trial ID')
    require(any(g.load(p).get('trial')==tid for p in STORE.glob('*.child.json')),'Unknown evolution trial')
    path=ROOT/'trials'/tid/'state.json'
    while True:
        state=g.load(path)
        if state['status'] not in ('running','queued'):
            return dict(trial=tid,status=state['status'],error=state.get('error'),verdicts=[(x['case'],x['verdict']) for x in state.get('cases',[]) if 'verdict' in x])
        time.sleep(3)
if __name__=='__main__':
    STORE.mkdir(exist_ok=True,parents=True)
    if sys.argv[1] in ('run','preview'):spawn(json.loads(Path(sys.argv[2]).read_text(encoding='utf-8-sig')),sys.argv[1]=='preview')
    elif sys.argv[1] in ('review','confirm'):
        import evolution_review as er
        print(json.dumps(er.review(g.load(ROOT/'leader.json')) if sys.argv[1]=='review' else er.confirm(sys.argv[2]),ensure_ascii=False))
    elif sys.argv[1]=='wait':
        print(json.dumps(wait_for_trial(sys.argv[2])))
    elif sys.argv[1]=='sources':
        from paired_states import discover
        for row in discover():
            tid=row['trial']
            try:
                rec=g.load(ROOT/'trials'/tid/'preaction-tile.json')
                match=all(rec['branches'][k].get('target_path')==row['diagnosis'].get('path') for k in ('source','donor'))
                sites=sorted(set.intersection(*(set(rec['branches'][k]['files']) for k in ('source','donor','protected'))))
                print(tid,row['task'].split('/')[-1],row['diagnosis']['mode'],len(sites),'aligned' if match and row['diagnosis'].get('step') else 'recapture')
            except (KeyError,FileNotFoundError):print(tid,'incomplete')
    elif sys.argv[1]=='check':
        print('OK calibration='+sys.argv[2]+' bundle_sha256='+calibration(sys.argv[2],live()[0])[1])
    elif sys.argv[1]=='pool':
        leader=g.load(ROOT/'leader.json')
        records=list(history(leader))
        print(json.dumps(dict(leader=leader,local_survivors=[r['adapter'] for r in eligible(records)],attempts=[dict(adapter=r['adapter'],trial=r['trial'],outcome=r['outcome'],operator=r['operator'],layers=list(r['genes']),question=r['plan']['question'],prediction=r['child']['prediction'],reason=r.get('reason'),counts=r.get('counts')) for r in records]),ensure_ascii=False))
    elif sys.argv[1]=='status':
        for r in history(g.load(ROOT/'leader.json')):print(r['adapter'],r['operator'],r['trial'],r['outcome'],r.get('counts'))

