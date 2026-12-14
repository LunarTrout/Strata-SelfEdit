"""Select one reversible diagnostic proposal across observed tasks. No publication."""
from paired_states import *
import projection_tools as pt
def snapshot(d,role,label):
    branch=d['branches'][role]
    p=pt.workspace_file(branch['files'][label])
    if hashlib.sha256((p.parent.parent/'prompt.tokens').read_bytes()).hexdigest()!=branch['digest']:raise ValueError('Wrong replay')
    fmt='fp16' if (p.parent/f'base.{label}.input.u16').exists() else 'f32'
    return tuple(np.asarray(z) for z in pt.snapshot(str(p),fmt))

def replica_delta(d,label):
    x,y=snapshot(d,'source',label)
    return x,snapshot(d,'donor',label)[1]-y

def validate_repetition(data,label,model,leader):
    keys={d['key'] for d in data}
    seen={d['branches'][role]['digest'] for d in data for role in ('source','donor')}
    checks={}
    for path in sorted(g.ROOT.glob('trials/*/preaction-tile.json')):
        rec=g.load(path)
        if rec['runtime']!=leader['trial_runtime'] or rec['source_id'] not in keys:continue
        if not all(label in rec['branches'].get(k,{}).get('files',{}) for k in ('source','donor')):continue
        if any(rec['branches'][k]['digest'] in seen for k in ('source','donor')):continue
        mined=c.mine(rec['trial_id'])
        if not mined['fit_ready']:continue
        from decision_audit import inspect
        diag=inspect(rec['trial_id'])
        if diag['mode']!=inspect(data[0]['trial_id'])['mode'] or any(rec['branches'][k].get('target_path')!=diag.get('path') for k in ('source','donor')):continue
        x,y=replica_delta(rec,label)
        shift=x@np.array(model['rights']).T@np.array(model['lefts'])
        error=float(np.linalg.norm(shift-y)/max(np.linalg.norm(y),1e-12))
        if not np.isfinite(error) or error>=1 or not np.linalg.norm(y):raise ValueError('Independent pair did not reproduce shift')
        checks[rec['trial_id']]=error
    return checks

def screen(ids,pack=False):
    leader=g.load(g.ROOT/'leader.json')
    from decision_audit import inspect
    data=[];failure_modes=set()
    for tid in ids:
        folder,s=c.iteration.trial(tid)
        m=c.mine(tid)
        if not m['fit_ready']:raise ValueError('Require clean contrast')
        rec=g.load(folder/'preaction-tile.json')
        if set(rec['branches'])!={'source','donor','protected'}:raise ValueError('Incomplete branches. Wait for the collector.')
        if rec['runtime']!=leader['trial_runtime'] or rec['trial_id']!=tid or leader['adapter_id']:raise ValueError('Runtime or parent mismatch')
        rows={r['case']:r for r in g.records(s)}
        for role,branch in rec['branches'].items():
            if branch['case']!=m['matched'][0].get(role,m['controls'][0]):raise ValueError('Wrong leg')
        pair=m['matched'][0]
        diagnosis=inspect(tid)
        failure_modes.add(diagnosis['mode'])
        if pack and (not diagnosis.get('step') or any(rec['branches'][k].get('target_path')!=diagnosis.get('path') for k in ('source','donor'))):
            raise ValueError('Recapture at the actual artifact write before packing.')
        rec['key']=g.source_key(rows[m['matched'][0]['source']])
        rec['control']=g.source_key(rows[m['controls'][0]])
        data.append(rec)
    tasks={r['key'] for r in data}
    if pack and len(failure_modes)>1:raise ValueError('Different delivery failure modes. Separate missing artifact from incorrect artifact.')
    if not all(tasks) or len(tasks)!=len(ids) or tasks.intersection(r['control'] for r in data):raise ValueError('Duplicate task or control leakage')
    layers=set.intersection(*(set(d['branches'][k]['files']) for d in data for k in ('source','donor','protected')))
    if not layers:raise ValueError('No common reproducible sites')
    scores=[];engines=set()
    for label in sorted(layers):
        rows=[];protected={};pairs=[]
        for d in data:
            def read(role):
                b=d['branches'][role]
                f=pt.workspace_file(b['files'][label])
                report=g.load(f.parent/'result.json')
                engines.add(report['engine_pid'])
                if len(engines)!=1 or report['circuit']['targets'][label][2]!=b['position'] or hashlib.sha256((f.parent.parent/'prompt.tokens').read_bytes()).hexdigest()!=b['digest']:raise ValueError('Incompatible scan')
                if any(f.read_bytes()!=(f.parent/f'{arm}.{label}.before.f32').read_bytes() for arm in ('sham','rollback')):raise ValueError('Unstable scan')
                fmt='fp16' if (f.parent/f'base.{label}.input.u16').exists() else 'f32'
                x,y=pt.snapshot(str(f),fmt)
                return str(f),np.array(x),np.array(y)
            a,x,y=read('source');b,z,w=read('donor');p,u,_=read('protected')
            protected[u.tobytes()]=(p,u)
            rows.append((d['key'],x,w-y))
            pairs.append(dict(trial_id=d['trial_id'],source=a,donor=b))
        if len(rows)<2:continue
        try:model=c.choose(rows,[v for _,v in protected.values()],4)
        except ValueError:continue
        scores.append((max(model['omitted_task_relative_errors']),dict(layer=int(label[1:]),pairs=pairs,protected=[p for p,_ in protected.values()],input_format='auto')))
    scores.sort(key=lambda i:i[0])
    result=dict(failure_modes=sorted(failure_modes),tasks=len(tasks),sites=len(layers),eligible=len(scores),errors={s['layer']:v for v,s in scores})
    if pack:
        # Re-evaluate the selected site on disjoint branch pairs of the same tasks.
        # Reject a missing replication, never search the replication set for another winner.
        if not scores:raise ValueError('No transferable candidate')
        layer=scores[0][1]['layer']
        label='L%d'%layer
        model=c.choose([(d['key'],*replica_delta(d,label)) for d in data],
                       [snapshot(d,'protected',label)[0] for d in data],4)
        checks=validate_repetition(data,label,model,leader)
        if not checks:raise ValueError('Collect another independent matched packet for at least one fitted task before packing.')
        result['repeat_errors']=checks
    if scores:
        spec=dict(hypothesis='Pre-action projection shift shared across independent mixed-outcome tasks improves fresh paired decisions while preserving controls. Exploratory site selection.',sites=[scores[0][1]])
        path=g.ROOT/'trials'/('screen-'+g.digest(spec)[:24]+'.json')
        c.r.write_json(path,spec)
        result['spec']=str(path)
        if pack:result['candidate']=c.fit(spec)
    return result
if __name__=='__main__':print(json.dumps(screen([x for x in sys.argv[1:] if x!='--pack'],'--pack' in sys.argv)))

