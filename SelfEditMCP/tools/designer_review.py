"""Reconstruct forecasts from the original submitted bundle, never from agent claims."""
import sys,json,re,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import research_gate as g
def verdict(report,stage):
    sm=report.get('summary') or {}
    pairs=report.get('pairs') or []
    if not pairs:return 'no_pairs'
    if any(p.get('verdict')=='loss' for p in pairs):return 'harm'
    if any(p.get('verdict') in ('error','invalid','budget_wall') or any(
        p.get(side,{}).get(k) for side in ('base','candidate') for k in ('cached','budget_wall','contract_budget_exhausted','error')) for p in pairs):return 'inconclusive'
    if not sm.get('passed') or sm.get('partial'):return 'miss'
    if any(p.get('verdict') not in ('tie','win') for p in pairs):return 'miss'
    if any(p.get('verdict')=='win' and (not p.get('confirmation',{}).get('confirmed') or not p.get('confirmation',{}).get('independent')) for p in pairs):return 'inconclusive'
    repairs=[p for p in pairs if p.get('verdict')=='win' and p.get('reason')=='candidate passed, base failed' and not p.get('regression')]
    if stage=='transfer':repairs=[p for p in repairs if p.get('held_out')]
    return 'repair' if repairs else 'no_quality_gain'
def ancestry(adapter,examples):
    """Negative evidence only. A newer timestamp never proves derivation."""
    info=g.load(ROOT/'adapters'/(adapter+'.json'))
    files=[ROOT/'trials'/x/'result.json' for x in examples if isinstance(x,str) and re.fullmatch('[a-f0-9]{24}',x)]
    if not files or len(files)!=len(examples) or not all(p.is_file() for p in files):
        return {'status':'no_verified_examples'}
    latest=max(p.stat().st_mtime_ns for p in files)
    from hashlib import sha256
    result={}
    for i,c in enumerate(info.get('components',[])):
        f=(ROOT/c['proposal_ref']).resolve()
        name=str(i)+' '+c['tensor']
        if ROOT not in f.parents or not f.is_file() or sha256(f.read_bytes()).hexdigest()!=c['proposal_sha256']:
            result[name]='missing_or_changed'
        elif f.stat().st_mtime_ns < latest:
            result[name]='predates_evidence'
        else:
            result[name]='chronology_only'
    return result or {'status':'no_factor_metadata'}

def scan():
    leader=g.load(ROOT/'leader.json')
    rows=[]
    for f in (ROOT/'trials').glob('*/state.json'):
        if not re.fullmatch('[a-f0-9]{24}',f.parent.name):continue
        state=g.load(f)
        if not state.get('adapter_id') or state.get('target_parent')!=leader.get('adapter_id'):continue
        sub=g.load(f.parent.with_suffix('.json'))
        if sub.get('target_parent')!=leader.get('adapter_id'):continue
        bundle=sub.get('bundle') or {}
        spec=bundle.get('designer') or {}
        path=f.parent/'result.json'
        report=g.load(path) if path.exists() else {}
        sm=report.get('summary') or {}
        if sm.get('research_protocol')!=g.PROTOCOL or (sm.get('identity') or {}).get('trial_runtime')!=leader['trial_runtime']:continue
        stage='local' if bundle.get('promotion')=='diagnostic' else 'transfer'
        p=spec.get('p_repair') if isinstance(spec,dict) else None
        method=spec.get('method') if isinstance(spec,dict) else None
        forecast=type(p) in (float,int) and 0<=p<=1 and isinstance(method,str) and bool(method.strip())
        rows.append(dict(start=state.get('started_at') or 0,trial=f.parent.name,adapter=state['adapter_id'],stage=stage,
                         forecast=p if forecast else None,method=method if forecast else 'unregistered',
                         outcome=verdict(report,stage),route=sm.get('next_experiment',{}).get('route'),
                         tokens=sm.get('tokens_spent'),published=bool(state.get('published'))))
    return sorted(rows,key=lambda x:(x['start'],x['trial']))
def summarize(rows):
    groups=collections.defaultdict(list)
    seen=set()
    for x in rows:
        key=(x['adapter'],x['stage'])
        if key in seen:continue
        seen.add(key)
        groups[x['stage'],x['method']].append(x)
    out=[]
    for (stage,method),xs in groups.items():
        resolved=[x for x in xs if x['outcome'] not in ('no_pairs','inconclusive') and x['forecast'] is not None]
        out.append(dict(stage=stage,method=method,attempts=len(xs),counts=dict(collections.Counter(x['outcome'] for x in xs)),
                        scored=len(resolved),brier=sum((x['forecast']-int(x['outcome']=='repair'))**2 for x in resolved)/len(resolved) if resolved else None))
    return out
if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[1]=='ancestry':
        assert re.fullmatch('[a-f0-9]{24}',sys.argv[2])
        print(ancestry(sys.argv[2],sys.argv[3:]))
        sys.exit(0)
    rows=scan()
    result=dict(by_first_evaluable_packet=summarize(rows),all_trials=rows)
    (ROOT/'trials/logic-fork/designer.json').write_text(json.dumps(result,indent=2))
    print(result['by_first_evaluable_packet'])
    print('Latest',rows[-3:])
