from lab import *
import numpy as np
def validate(x,sites):
    e.require(type(x)==dict and set(x)=={'hypothesis','prediction','falsifier','layers','rate','method'},'wrong fields')
    e.require(type(x['falsifier'])==str,'falsifier must be a single sentence describing an observable failure, never an array or grid')
    for k in ['hypothesis','prediction','falsifier']:e.require(type(x[k])==str and 10<=len(x[k].strip())<=800,'need specific predictions')
    a=x['layers']
    e.require(type(a)==list and 1<=len(a)<=2 and all(type(i)==int and str(i) in sites for i in a) and len(set(a))==len(a),'invalid layer')
    e.require(type(x['rate']) in (int,float) and 0<x['rate']<=1 and x['method'] in ('blend','ridge'),'invalid operator')
    return x
def contrast(t):
    folder,_=e.c.iteration.trial(t)
    m=e.c.mine(t)['matched'][0]
    def shape(x):
        if not isinstance(x,list):return ()
        dims={shape(y) for y in x}
        return (len(x),)+(next(iter(dims)) if len(dims)==1 else ('ragged',))
    try:
        a,b=[json.loads(g.load(folder/(m[k]+'.base.json'))['files']['answer.json']) for k in ('source','donor')]
        if shape(a)!=shape(b):return dict(mode='layout_or_size',failed=shape(a),passed=shape(b))
        if len(shape(a))!=3 or 'ragged' in shape(a):return dict(mode='unknown')
        return dict(mode='content',shape=shape(a),changed_cells=int(np.count_nonzero(np.array(a)!=np.array(b))))
    except (ValueError,TypeError,KeyError):return dict(mode='unknown')

def author(t,pair):
    l,s,slots=check()
    base=l['adapter_id']
    stats={}
    inherited={str(c['layer']):c['rank'] for c in s.load('adapters',base)['components']} if base else {}
    bank=e.get_bank(pair,l)
    for k in slots:
        if inherited.get(k,0)>=slots[k]['rank']:continue
        try:samples=[e.snapshot(d,'donor','L'+k)[1]-e.snapshot(d,'source','L'+k)[1] for d in bank]
        except KeyError:continue
        if any('L'+k not in d['branches']['protected']['files'] for d in bank):continue
        a,b=[z.astype(float) for z in samples]
        stats[k]=[slots[k]['kind'],round(float(a@b/(np.linalg.norm(a)*np.linalg.norm(b)+1e-20)),4)]
    e.require(stats,'No room to expand accepted factors')
    observed=[]
    for source in pair:
        folder,sub=e.c.iteration.trial(source)
        m=e.c.mine(source)['matched'][0]
        for role in ('source','donor'):
            leg=g.load(e.c.r.leg_artifact(folder,m[role],'base'))
            grid=leg.get('files',{}).get('answer.json','')
            observed.append([source,role,len(leg.get('events',[])),grid[:500],leg['usage'].get('completion_tokens')])
    mode='Layer: [kind, cosine of donor minus failure output shifts across two distinct tasks]. Blend mixes shifts, ridge fits reduced rank protected regression. Cosine is not causality. Failure modes '+str([contrast(z) for z in pair])+' ARC expects a list of grids (3D). Same shape with changed cells is a content error. Do not infer a formatting issue. '
    history=[v for v in events() if 'choice' in v or 'done' in v][-8:]
    # Compare submitted dev artifacts, never disclose held-out targets or oracle code.
    for v in [u for u in events() if 'testing' in u][-4:]:
        folder=ROOT/'trials'/v['testing']
        if not (folder/'result.json').exists():continue
        for row in g.load(folder/'result.json').get('pairs',[]):
            if row.get('held_out') or row.get('regression'):continue
            outputs=[g.load(e.c.r.leg_artifact(folder,row['case'],arm)).get('files',{}).get('answer.json') for arm in ('base','candidate')]
            def rank(z):
                try:return np.asarray(json.loads(z)).ndim
                except (TypeError,ValueError):return None
            history.append(dict(adapter=v['adapter'],verdict=row['verdict'],same_submission=outputs[0]==outputs[1],array_depths=list(map(rank,outputs)),required_depth=3))

    prompt="""You are Qwen editing your own weights. Design a falsifiable intervention for the observed failure on an independent ARC training task. Max budget. Each measured source is a failed trajectory paired with a successful donor on the same task. The validation task is unknown. Avoid fitting answer text, changing harness or selecting on held-out answers. Prior attempts on one repeated task gave zero transferable gains. Use prior outcomes and measured evidence. Return ONLY one JSON object with exactly these fields: hypothesis, prediction, falsifier (specific strings), layers (one or two distinct integer indices from sites), rate (positive number <=1), method ("ridge" or "blend"). No code. """+mode+json.dumps(dict(sites=stats,observations=observed,history=history))
    params=dict(g.load(ROOT/'trials'/pair[0]/'result.json')['baseline'][0]['params'])
    params.update(max_tokens=4096,wall=4096,reasoning_budget_tokens=3072)
    accepted=request_choice(pair,l,s,params,base,stats,prompt)
    if accepted is None:return
    x,leg=accepted
    emit(choice=x,calibration=t,author=base,session=leg.get('pi_session'))
    edits=[]
    for i in x['layers']:
        edits.append(dict(layer=i,rank=1,rate=x['rate'],method=x['method']))
    plan=dict(question=x['hypothesis'],falsifier=x['falsifier'],calibration=t,captures=pair,children=[dict(seed=int(g.digest([t,x])[:8],16),operator='lab-'+x['method'],edits=edits,hypothesis=x['hypothesis'],prediction=x['prediction'])])
    check()
    if t is None:
        child=plan['children'][0]
        genes={}
        for op in edits:
            k=str(op['layer'])
            left,right=e.factors(bank,int(k),1,op['rate'],child['seed'],op['method'])
            genes[k]=e.freeze(int(k),left,right,slots[k])
        e.require(check()[0]==l,'leader changed')
        aid=s.pack_factored_adapter([dict(proposal=v) for k,v in sorted(genes.items())],child['hypothesis'],parent=base)['adapter_id']
        record=dict(adapter=aid,leader=l,genes=genes,plan=plan,session=leg['pi_session'])
        e.c.r.write_json(D/('draft-'+aid+'.json'),record)
        emit(frozen=aid,pair=pair,layers=list(genes))
        return record
    e.spawn(plan)
    matches=[r for r in e.history(l) if r['plan']==plan]
    e.require(len(matches)==1,'Unknown submission')
    wait(matches[0]['trial'])


def request_choice(pair,l,s,params,base,stats,prompt):
    for attempt in range(2):
        check()
        leg=e.c.r.run_bound_leg(s.TRIAL_SERVER,s.TRIAL_MODEL,dict(driver=dict(id='pi_prompt'),input=dict(prompt=prompt)),params,base,dict(lease_overhead_s=0.0))
        e.c.r.write_json(D/('author-'+g.digest(leg)[:16]+'.json'),leg)
        e.require(leg.get('adapter_ok') and leg.get('adapter_proof') and leg.get('finish')=='stop',str(leg.get('error') or 'unverified author'))
        try:
            raw=leg['content'].strip().removeprefix('```json').removesuffix('```').strip()
            x=validate(json.loads(raw),stats)
            x['layers'].sort()
            for f in D.glob('draft-*.json'):
                prior=g.load(f)
                if prior['leader']!=l or set(prior['plan']['captures'])!=set(pair):continue
                ops=prior['plan']['children'][0]['edits']
                e.require(not (sorted(op['layer'] for op in ops)==x['layers'] and all(op['method']==x['method'] and op['rate']==x['rate'] for op in ops)),'Repeated edit even if layer order changes')
            break
        except ValueError as exc:
            emit(rejected_proposal=pair,reason=str(exc)[:240],session=leg.get('pi_session'),attempt=attempt+1)
            prompt+=' Rejected: '+str(exc)[:200]+'. Use one JSON object. hypothesis, prediction, falsifier must each be a SINGLE sentence string. Never copy grids. Example falsifier: "Reject if either target fails or the protected task regresses."'
    else:
        emit(skipped_pair=pair,parent=base,runtime=l['trial_runtime'],reason='writer_schema')
        return None
    return x,leg
