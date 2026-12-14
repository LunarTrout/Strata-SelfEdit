"""Offline diagnosis only. Never change a grade or send donor content into replay."""
import json,sys
import contrast_cycle as c
from trajectory_tools import make_bundle
g=c.g
def classify(a,b):
    if a is None:return 'missing_artifact'
    if a==b:return 'identical_artifact'
    def strict(items):
        if len(dict(items))!=len(items):raise ValueError()
        return dict(items)
    def parse(x):return json.loads(x,object_pairs_hook=strict)
    def eq(x,y):return json.dumps(x,sort_keys=True,allow_nan=False)==json.dumps(y,sort_keys=True,allow_nan=False)
    try:
        y=parse(b)
        x=parse(a)
        if eq(x,y):return 'same_json'
        if eq([x],y):return 'missing_singleton_list'
        if eq(x,[y]):return 'extra_singleton_list'
        return 'different_json_unlocalized'
    except (ValueError,TypeError):return 'unresolved_encoding'
def inspect(tid,index=0):
    p,s=c.iteration.trial(tid)
    mined=c.mine(tid)
    if not mined['fit_ready']:raise ValueError('Require a clean baseline contrast')
    pair=mined['matched'][index]
    rows={x['case']:x for x in g.records(s)}
    row=rows[pair['source']]
    a,b=[g.load(p/(pair[k]+'.base.json')) for k in ('source','donor')]
    if g.source_key(row)!=g.source_key(rows[pair['donor']]):raise ValueError('Different task')
    paths={k for k,v in b.get('files',{}).items() if row['input'].get('files',{}).get(k)!=v}
    agreed=paths & set(a.get('files',{}))
    if len(agreed)==1:paths=agreed
    if len(paths)!=1:return dict(mode='ambiguous_artifacts',step=None)
    path=next(iter(paths))
    value=a.get('files',{}).get(path)
    steps=[e['step'] for e in a.get('events',[]) if e['action'].get('args',{}).get('path')==path and e['action']['args'].get('content')==value and value is not None]
    return dict(mode=classify(value,b['files'][path]),step=steps[0] if steps else None,path=path,
                task=g.source_key(row),case=pair['source'])
def depth(value):
    if type(value) is int:return 0
    if not isinstance(value,list) or not value:raise ValueError('Need a nonempty uniform integer array')
    ds={depth(v) for v in value}
    if len(ds)!=1:raise ValueError('Ragged nesting')
    return 1+ds.pop()
def replay(tid,expected_depth=None,public_case=None):
    if public_case is None:
        info=inspect(tid)
    else:
        case,path=public_case
        p,s=c.iteration.trial(tid)
        row=next(x for x in g.records(s) if x['case']==case)
        if row.get('held_out') or '/training/' not in row['source']['url'] or s.get('target_parent') or expected_depth is None:raise ValueError('Public development baseline only')
        leg=g.load(p/(case+'.base.json'))
        if leg.get('error') or not leg.get('adapter_ok') or leg.get('budget_wall') or leg.get('finish')!='stop':raise ValueError('Unclean leg')
        writes=[e['step'] for e in leg['events'] if e['action']['args'].get('path')==path and e['action']['args'].get('op')=='write' and e['action']['args'].get('content')==leg['files'][path]]
        actual=depth(json.loads(leg['files'][path]))
        if not writes or abs(expected_depth-actual)!=1:raise ValueError('No single-level mismatch')
        info=dict(case=case,path=path,step=writes[-1],mode='missing_singleton_list' if actual<expected_depth else 'extra_singleton_list')
    if not info.get('step') or info['mode'] not in ('missing_singleton_list','extra_singleton_list'):raise ValueError('Require observed structural mismatch')
    p,s=c.iteration.trial(tid)
    if g.load(p/'result.json')['summary']['identity']['trial_runtime']!=g.load(g.ROOT/'leader.json')['trial_runtime']:raise ValueError('Runtime mismatch')
    case=info['case']
    leg=g.load(p/(case+'.base.json'))
    row=next(x for x in g.records(s) if x['case']==case)
    step=info['step']
    obs=next(e['observation'] for e in leg['events'] if e['step']==step)
    if expected_depth is not None:
        if type(expected_depth) is not int or expected_depth<=0:raise ValueError('Provide depth from public task specification')
        actual=depth(json.loads(leg['files'][info['path']]))
        if actual==expected_depth:raise ValueError('No nesting discrepancy')
    branches=[]
    for role,msg in [('observed',None),('control','Before finishing, check the reasoning behind your result against the task.'),('intervention','Before finishing, check the written artifact against the requested output structure.')]:
        arm=dict(role=role,id=role,oracle=row['oracle'],graders=row['graders'])
        if expected_depth is not None and role!='observed':
            msg=('Public output contract check: JSON syntax is valid. Review the saved file before finishing.' if role=='control' else
                 f'Public output contract check: JSON array nesting depth is {actual}, required depth is {expected_depth}. Review the saved file before finishing.')
        if msg:arm['observation']=obs+'\n'+msg
        branches.append(arm)
    bundle=make_bundle(leg,dict(trial_id=tid,case_id=case),step,'Does structure review improve artifact repair?',branches,2048,'max',3)
    if expected_depth is not None:bundle['experiment']['public_array_depth']=expected_depth
    for x in bundle['groups'][0]['cases']:
        x.update(fresh_replay=True,source=row['source'],family=row['family'])
    bundle['budget']=dict(max_total_tokens=400000)
    path=g.ROOT/'trials/manifests'/('repair-'+g.digest(bundle)[:24]+'.json')
    c.r.write_json(path,bundle)
    return path.relative_to(g.ROOT).as_posix()
if __name__=='__main__':
    if len(sys.argv)>1:print(replay(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else None,tuple(sys.argv[3:5]) if len(sys.argv)==5 else None))
    else:
        from paired_states import discover
        for item in discover():print(item['trial'],inspect(item['trial']))

