"""Matched parent repeats, unstable-transition mining and cross-task factor fitting."""
import argparse,json,re,os
from pathlib import Path
import research_gate as g
import trials_runner as r
import iteration

def prepare(trial_id,case_id,control_trial,control_case,repeats=3):
    if not 2<=repeats<=6:raise ValueError("Choose 2-6 independent repeats")
    leader=g.load(g.ROOT/'leader.json')
    def source(tid,cid):
        p,s=iteration.trial(tid)
        c=next(x for x in g.records(s) if x['case']==cid)
        result=g.load(p/'result.json')
        if result['summary']['identity'].get('trial_runtime')!=leader['trial_runtime'] or s.get('target_parent')!=leader['adapter_id']:
            raise ValueError("Recapture source on this runtime and parent")
        if not c.get("source") or c.get("held_out"): raise ValueError("Use identified development cases only")
        if c["source"].get("dataset")=="ARC-AGI-2" and "/training/" not in c["source"]["url"]:raise ValueError("Evaluation split reserved")
        if not all(x['id'] in ('workspace_tests','exact_answer','python_tests') for x in c['graders']):raise ValueError('Need strict verifier')
        params=next(x['params'] for x in result.get('baseline',[])+result.get('pairs',[]) if x['case']==cid)
        if params['reasoning_effort']!='max':raise ValueError("Requalify in Max")
        return dict(c,**{k:params[k] for k in ('max_tokens','reasoning_effort','reasoning_budget_tokens','sampling')},
                    fresh_replay=True,held_out=False)
    t=source(trial_id,case_id); c=source(control_trial,control_case)
    rows=[dict(t,id=f'probe-{i}',regression=False) for i in range(repeats)]
    rows.append(dict(c,id='protected',regression=True))
    for row in rows:
        row.pop('case',None);row.pop('case_key',None)
    g.validate_design(rows)
    bundle=dict(promotion='diagnostic',experiment=dict(contrast_replay=True,origin=[trial_id,case_id],control=[control_trial,control_case]),
                groups=[dict(id='matched',cases=rows)],budget=dict(max_total_tokens=sum(2*(x['max_tokens']+60000) for x in rows)))
    dest=g.ROOT/'trials/manifests'/('contrast-'+g.digest(bundle)[:24]+'.json')
    r.write_json(dest,bundle)
    return dict(manifest_ref=dest.relative_to(g.ROOT).as_posix(),parent_id=leader['adapter_id'])

def mine(trial_id):
    p,s=iteration.trial(trial_id)
    body=g.load(p/'result.json')
    by={c['case']:c for c in g.records(s)}
    groups={}
    clean=set()
    controls=set()
    for row in body.get('baseline',[]):
        c=by[row['case']]
        if c.get('held_out') or row['verdict'] not in ('pass','fail'):continue
        leg=g.load(r.leg_artifact(p,row['case'],'base'))
        if leg.get('error') or not leg.get('adapter_ok') or leg.get('cached') or leg.get('budget_wall') or leg.get('finish')!='stop':continue
        clean.add(row['case'])
        if c.get('regression'):
            if row['verdict']=='pass':controls.add(row['case'])
            continue
        signature=g.digest([c['input'],c['oracle'],c['driver'],c['graders'],row['params']])
        groups.setdefault(signature,{}).setdefault(row['verdict'],[]).append((row['case'],leg))
    pairs=[]
    for sig,arms in groups.items():
        if not arms.get('pass') or not arms.get('fail'):continue
        for (bad,x),(good,y) in zip(arms['fail'],arms['pass']):
            a=x.get('events',[]);b=y.get('events',[])
            step=0
            while step<min(len(a),len(b)) and all(a[step].get(k)==b[step].get(k) for k in ('action','observation')):step+=1
            pairs.append(dict(source=bad,donor=good,signature=sig,first_observable_difference=step+1 if max(len(a),len(b))>step else None,
                        source_file=str(r.leg_artifact(p,bad,'base')),donor_file=str(r.leg_artifact(p,good,'base'))))
    # Matched parent-only packets predating the marker can support exploratory fits.
    # This never grants eligibility for promotion or held-out evaluation.
    eligible=(s.get('kind')=='baseline_submission' and s.get('target_parent')==g.load(g.ROOT/'leader.json')['adapter_id'] and
              len(controls)==1 and all(x.get('fresh_replay') and x.get('source') and
              x.get('reasoning_effort')=='max' and x.get('graders') and
              all(v['id'] in ('workspace_tests','exact_answer','python_tests') for v in x['graders'])
              for x in by.values()) and len({g.source_key(x) for x in by.values()})==2 and
              len(groups)==1 and all(x['case'] in controls or not x.get('regression') for x in by.values()))
    return dict(fit_ready=bool(pairs and clean==set(by) and eligible),controls=sorted(controls),matched=pairs,groups=[{k:len(v) for k,v in arms.items()} for arms in groups.values()],
                next='Localize BEFORE divergent action, compare donor against sham and rollback. Never fit answer tokens.' if pairs else 'No matched contrast. Do not fit this sample alone.')

def choose(rows,protected,rank):
    import numpy as np
    from projection_analysis import fit_rank_r
    if len(rows)<2 or len({x[0] for x in rows})!=len(rows) or not protected:raise ValueError('Need distinct tasks and protected rows')
    if any(not np.linalg.norm(d)>1e-12 for _,x,d in rows):raise ValueError('Zero or invalid displacement')
    def fit(data,n):
        return fit_rank_r([x[1] for x in data],[x[2] for x in data],protected,n)
    scores=[]
    for n in range(1,min(rank,len(rows)-1)+1):
        folds=[]
        for i,(_,x,delta) in enumerate(rows):
            m=fit(rows[:i]+rows[i+1:],n)
            pred=np.asarray(x)@np.array(m['rights']).T@np.array(m['lefts'])
            folds.append(float(np.linalg.norm(pred-delta)/max(np.linalg.norm(delta),1e-12)))
        scores.append((max(folds),n,folds))
    best,n,folds=min(scores)
    if not np.isfinite(folds).all() or not best<1:raise ValueError('No rank beats zero shift on every omitted task. Change site or hypothesis.')
    m=fit(rows,n)
    m['omitted_task_relative_errors']=folds
    return m

def fit(spec):
    import numpy as np
    import projection_tools as pt
    from urllib.request import urlopen
    leader=g.load(g.ROOT/'leader.json')
    with urlopen(pt.HOT_SERVER+'/v1/adapter-leases/capabilities',timeout=5) as res:slots=json.load(res)['factored_slots']
    with urlopen(pt.HOT_SERVER+'/v1/status',timeout=5) as res:
        if json.load(res)['trial_runtime']!=leader['trial_runtime']:raise ValueError('Runtime changed')
    if leader.get('adapter_id'):raise ValueError("Bare scans cannot stand in for parent-conditioned activations. Use parent captures via build_projection_program.")
    os.environ['STRATA_SELFEDIT_NATIVE']=str(g.ROOT.parent/'models/qwen4'/leader['trunk'])
    import server
    entries=[];reports=[]
    engines=set()
    for site in spec['sites']:
        seen=set()
        layer=site['layer'];slot=slots[str(layer)]
        tensor='blk.%d.%s.weight'%(layer,'attn_output' if slot['kind']=='qsa' else 'ssm_out')
        def read(ref):
            path=pt.workspace_file(ref)
            if path.name!='base.L%d.before.f32'%layer:raise ValueError('Use exact same-site base.Ln.before.f32')
            report=g.load(path.parent/'result.json')
            op,l,pos=report['circuit']['targets']['L%d'%layer]
            if l!=layer or op!=('qsa_output' if slot['kind']=='qsa' else 'ssm_output'):raise ValueError('Site mismatch')
            fmt=site.get('input_format','auto')
            if fmt=='auto':
                prefix=str(path)[:-len('.before.f32')]
                formats=[kind for kind,suffix in [('fp16','.input.u16'),('f32','.input.f32')] if Path(prefix+suffix).is_file()]
                if len(formats)!=1:raise ValueError('Missing or ambiguous projection input')
                fmt=formats[0]
            x,y=pt.snapshot(str(path),fmt)
            if len(x)!=slot['input_dim'] or len(y)!=slot['output_dim']:raise ValueError('Wrong width')
            engines.add(report.get('engine_pid'))
            key=np.asarray(x,dtype='float32').tobytes()
            if key in seen or None in engines or len(engines)!=1:raise ValueError('Repeated state or incompatible captures')
            seen.add(key)
            return np.array(x),np.array(y)
        rows=[]
        for item in site['pairs']:
            mined=mine(item['trial_id'])
            if not mined['fit_ready']:raise ValueError('Require complete matched replay with passing control')
            pair=mined['matched'][item.get('pair_index',0)]
            _,s=iteration.trial(item['trial_id'])
            case=next(c for c in g.records(s) if c['case']==pair['source'])
            src=g.source_key(case)
            if not src or g.load(iteration.trial(item['trial_id'])[0]/'result.json')['summary']['identity']['trial_runtime']!=leader['trial_runtime']:raise ValueError('Missing source or wrong runtime')
            x,y=read(item['source']);_,donor=read(item['donor'])
            rows.append((src,x,donor-y))
        m=choose(rows,[read(f)[0] for f in site['protected']],slot['rank'])
        m.update(tensor=tensor,provenance=site)
        path=pt.WORK/(g.digest(m)+'.proposal.json')
        r.write_json(path,m)
        entries.append(dict(proposal=str(path)))
        reports.append(dict(layer=layer,rank=m['rank'],errors=m['omitted_task_relative_errors'],protected_rms=m['protected_shift_rms']))
    out=server.pack_factored_adapter(entries,spec['hypothesis'])
    return dict(adapter_id=out['adapter_id'],sites=reports,next='Screen only. Submit fresh paired local and independent transfer trials. Never bind directly.')

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    sub=cli.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('prepare')
    for k in ('trial_id','case_id','control_trial','control_case'):p.add_argument(k)
    p.add_argument('--repeats',type=int,default=3)
    sub.add_parser('mine').add_argument('trial_id')
    sub.add_parser('fit').add_argument('spec')
    a=vars(cli.parse_args());cmd=a.pop('cmd')
    print(json.dumps(fit(g.load(Path(a['spec']))) if cmd=='fit' else globals()[cmd](**a),ensure_ascii=False))

