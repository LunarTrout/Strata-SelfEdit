"""Read-only trial triage, and reproducible local replay manifests. No model calls."""
import json,re
from collections import Counter
import research_gate as g
import trials_runner as r
from trajectory_tools import make_bundle

def trial(tid):
    if not re.fullmatch('[a-f0-9]{24}',str(tid)):
        raise ValueError('Use the full 24-character trial id')
    p=g.ROOT/'trials'/tid
    return p,g.load(p.with_suffix('.json'))

def tail(text):
    return ' '.join(str(text or '').split())[-180:]

def audit_leg(data,case):
    content=data.get('content') or ''
    result={'tokens':(data.get('usage') or {}).get('completion_tokens'),'finish':data.get('finish')}
    if data.get('error'):result['error']=tail(data['error'])
    if data.get('budget_wall') or data.get('contract_budget_exhausted'):result['budget_bound']=True
    if content:result['final_excerpt']=tail(content)
    expected=(case.get('oracle') or {}).get('answer')
    if expected is not None and content and any(x['id']=='exact_answer' for x in case['graders']):
        # Diagnostic only. Do not silently relax the declared verifier.
        line=r.answer_line(content)
        if line.startswith('<') and line.endswith('>'):line=line[1:-1]
        if r.normalize(line)==r.normalize(expected) and r.normalize(content)!=r.normalize(expected):
            result['possible_format_mismatch']=True
    events=data.get('events') or []
    checkpoints={x['step'] for x in (data.get('trajectory') or {}).get('checkpoints',[])}
    if events:
        result['steps']=len(events)
        prior=None
        signals=[]
        for e in events:
            step=e['step']
            action=e.get('action') or {}
            obs=str(e.get('observation') or '')
            reason=None
            if re.search(r'(?im)^(exit [1-9]\d*\b|error:|traceback |.*(?:assertionerror|filenotfounderror|modulenotfounderror):)',obs):
                reason='tool failure'
            elif prior==action and action:reason='identical consecutive action'
            prior=action
            if reason:
                signals.append(dict(step=step,signal=reason,tool=action.get('tool'),detail=tail(obs),
                                    before=step-1 if step-1 in checkpoints else None,
                                    after=step if step in checkpoints else None))
        result['observations']=signals[:3]
        result['signal_count']=len(signals)
    return result

def review(trial_id,cursor=0,limit=3):
    p,sub=trial(trial_id)
    state=g.load(p/'state.json')
    path=next((p/n for n in ('result.json','pairs.partial.json') if (p/n).exists()),None)
    report=g.load(path) if path else {}
    rows={x['case']:x for x in (report.get('pairs') or report.get('baseline') or [])}
    cases=list(g.records(sub))
    keyset={g.key(c) for c in cases if not c.get('regression')}
    duplicate=any(c.get('regression') and g.key(c) in keyset for c in cases)
    reasons=[]
    if duplicate:reasons.append('Control duplicates target. Select an independently passed different task.')
    if state.get('error'): reasons.append(tail(state['error']))
    offset=max(0,int(cursor)); stop=min(len(cases),offset+max(1,min(10,int(limit))))
    items=[]
    for c in cases[offset:stop]:
        row=rows.get(c['case'],{})
        item={'case':c['case'],'verdict':row.get('verdict'),'input_hash':g.key(c)[:16]}
        for side in ['base','candidate']:
            f=r.leg_artifact(p,c['case'],side)
            if not f.is_file():continue
            leg=audit_leg(g.load(f),c)
            item[side]=leg
            if leg.get('possible_format_mismatch'):reasons.append('Final line matches after unwrapping but full answer fails. Audit official parser offline before retrying.')
            if leg.get('error'):reasons.append('Isolate infrastructure error before attributing failure.')
            if leg.get('budget_bound'):reasons.append('Inspect truncation. Move to a shorter prefix or adjust budget before attributing failure.')
            if leg.get('observations'):reasons.append('Inspect earliest observed failure and recovery with trajectory_checkpoints. A failed tool call alone is not causal evidence.')
        items.append(item)
    verdicts=Counter(row['verdict'] for row in rows.values())
    if state.get('leader'):reasons.append('Confirm editor binding and preserve the acquired controls.')
    elif verdicts['loss']:reasons.append('Reject candidate. Compare first divergent actions and inspect protected states.')
    elif verdicts['both_failed']:reasons.append('Both failed. Localize shared error, do not repeat full generation.')
    elif not reasons and state.get('status')=='baseline':reasons.append('Choose a reproducible failure and a separate passing control.')
    elif not reasons and sub.get('adapter_id') and state.get('status') in ('failed','passed'):
        try:
            g.evidence(g.ROOT,trial_id,sub['adapter_id'],sub.get('target_parent'),report['summary']['identity']['trial_runtime'])
            reasons.append('Local evidence passed. Freeze candidate and test fresh independent transfer.')
        except (ValueError,KeyError) as ex:reasons.append(str(ex))
    return dict(trial_id=trial_id,status=state.get('status'),counts=dict(verdicts),unique_targets=len(keyset),
                next_checks=list(dict.fromkeys(reasons)),items=items,next_cursor=stop if stop<len(cases) else None)

def restore(ref,max_tokens,max_steps):
    tid=ref['trial_id'];p,sub=trial(tid)
    c=next((c for c in g.records(sub) if c['case']==ref['case_id']),None)
    if not c:raise ValueError('Unknown source case')
    leg=g.load(r.leg_artifact(p,c['case'],'base'))
    if leg.get('error') or not leg.get('adapter_ok'):raise ValueError('Need a verified parent leg')
    if not any(x['id']=='workspace_tests' for x in c['graders']):
        raise ValueError('Use a workspace with original executable tests')
    if c['input'].get('environment') or leg.get('binary_files'):
        raise ValueError('Text checkpoint replay cannot reconstruct the container or binary state')
    role=dict(graders=c['graders'],oracle=c['oracle'])
    branches=[dict(role,id=k,role=k) for k in ('observed','control','intervention')]
    bundle=make_bundle(leg,ref,ref['checkpoint'],'observed prefix',branches,max_tokens,'max',max_steps)
    out=bundle['groups'][0]['cases'][0]
    out.update(fresh_replay=True,source=c.get('source'),family=c.get('family'))
    return out,sub.get('target_parent'),g.key(c),g.load(p/'result.json')['summary']['identity'].get('trial_runtime')

def prepare_local_replay(target,control,max_tokens=2048,max_steps=3):
    if not 1<=max_tokens<=r.MAX_TEST_OUTPUT_TOKENS:raise ValueError('Invalid token budget')
    t,parent,tk,rt=restore(target,max_tokens,max_steps)
    c,other,ck,rt2=restore(control,max_tokens,max_steps)
    if tk==ck or g.key(t)==g.key(c) or (g.source_key(t) and g.source_key(t)==g.source_key(c)):
        raise ValueError('Select a different source task for the control')
    active=g.load(g.ROOT/'leader.json')
    if rt!=rt2 or not rt or rt!=active.get('trial_runtime') or parent!=other or parent!=active.get('adapter_id'):
        raise ValueError('Different parent or runtime. Recapture both checkpoints.')
    cases=[dict(t,id='transition-a'),dict(t,id='transition-b'),dict(c,id='retained',regression=True)]
    bundle=dict(promotion='diagnostic',max_tokens=max_tokens,reasoning_effort='max',
                budget={'max_total_tokens':6*(max_tokens+max_steps*max(len(json.dumps(x['input'],ensure_ascii=False).encode())+max_tokens for x in cases))},
                experiment=dict(local_replay=True,target=target,control=control),
                groups=[dict(id='free-replay',cases=cases)])
    path=g.ROOT/'trials/manifests'/('replay-'+g.digest(bundle)[:24]+'.json')
    r.write_json(path,bundle)
    return dict(manifest_ref=path.relative_to(g.ROOT).as_posix(),parent_id=parent,
                next='Run baseline_trial first. Require fail/fail/pass under short limits without truncation. Then submit_trial with the same manifest and candidate.')

