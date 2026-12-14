"""Summarize public contract interventions separately from weight transfer."""
import json
import contrast_cycle as c
g=c.g
def summarize():
    rows=[]
    for f in g.ROOT.glob('trials/*/result.json'):
        d=g.load(f)
        if not d.get('baseline') or d['summary'].get('identity',{}).get('trial_runtime')!=g.load(g.ROOT/'leader.json')['trial_runtime']:continue
        p,s=c.iteration.trial(f.parent.name)
        exp=s['bundle'].get('experiment') or {}
        if 'public_array_depth' not in exp:continue
        cases={x['case']:x for x in g.records(s)}
        if set(cases)!={'observed','control','intervention'}:continue
        hashes=set();verdicts={};clean=True
        for b in d['baseline']:
            k=b['case'];x=cases[k]
            leg=g.load(p/(k+'.base.json'))
            inp=x['input'];msgs=inp['resume_messages']
            hashes.add(g.digest([x['source'],x['graders'],x['oracle'],inp['files'],msgs[:-1],b['params']]))
            if k!='observed':
                notice=msgs[-1]['content'][0]['text']
                if notice not in json.dumps(leg.get('trajectory'),ensure_ascii=False).replace('\\n','\n'):clean=False
            if leg.get('finish')!='stop' or not leg.get('adapter_ok') or any(leg.get(z) for z in ('error','budget_wall','cached','contract_budget_exhausted','truncated')):clean=False
            verdicts[k]=b['verdict']
        valid=clean and len(hashes)==1 and set(verdicts)==set(cases) and set(verdicts.values())<={'pass','fail'}
        from decision_audit import classify
        old=cases['intervention']['input']['files']
        new=g.load(p/'intervention.base.json').get('files',{}) if 'intervention' in verdicts else {}
        changes={k:classify(old.get(k),new[k]) for k in new if old.get(k)!=new[k]}
        only_wrapper=(len(changes)==1 and set(old)==set(new) and next(iter(changes.values())) in ('missing_singleton_list','extra_singleton_list'))
        rows.append(dict(only_wrapper=only_wrapper,trial=p.name,source=cases['observed']['source']['id'],clean=valid,verdicts=verdicts,
                         specific_repair=valid and only_wrapper and verdicts==dict(observed='fail',control='fail',intervention='pass')))
    return dict(scope='Conditioned repair of selected prior failures, no weight or benchmark gain inferred',rows=rows)
if __name__=='__main__':print(json.dumps(summarize(),indent=2))

