"""Mine outcome contrasts from editor-parent trajectories. Offline discovery only."""
from pathlib import Path
import json,sys,hashlib,collections
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import research_gate as g
def load(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def scan():
    leader=load(ROOT/'leader.json')
    counts=collections.Counter()
    groups=collections.defaultdict(dict)
    for result in sorted((ROOT/'trials').glob('*/result.json')):
        folder=result.parent
        if not folder.with_suffix('.json').exists():continue
        try:
            r=load(result)
            if (r.get('summary',{}).get('identity') or {}).get('trial_runtime')!=leader['trial_runtime']:continue
            sub=load(folder.with_suffix('.json'))
            if sub.get('target_parent')!=leader['adapter_id']:continue
            cases={c['case']:c for c in g.records(sub)}
        except (ValueError,OSError,KeyError,TypeError):continue
        for row in r.get('pairs',[]) or r.get('baseline',[]):
            name=row['case']
            case=cases.get(name)
            if not case or case.get('held_out') or row.get('held_out'):continue
            f=folder/(name+'.base.json')
            if not f.is_file() or f.parent!=folder:continue
            leg=load(f)
            if not leg.get('adapter_ok') or leg.get('cached') or leg.get('budget_wall') or leg.get('error') or (row.get('base') or {}).get('cached'):continue
            graders=row.get('base_graders') or row.get('graders') or []
            if not graders or any('timed out' in str(x) or 'could not run' in str(x) for x in graders):continue
            if any(x['id'] not in ('final_line','exact_answer','workspace_tests','workspace_action') for x in graders):continue
            verdict=all(x['passed'] for x in graders)
            key=g.digest([case['input'],case['driver'],case.get('oracle'),case['graders'],leg.get('params'),leg.get('input_sha256'),case.get('source')])
            output=g.digest([leg.get('files'),leg.get('content'),leg.get('reasoning')])
            groups[key][output]=dict(id=folder.name,case=name,ok=verdict,tokens=(leg.get('usage') or {}).get('completion_tokens'),source=case.get('source'),input_sha=leg.get('input_sha256'),session=leg.get('pi_session_id'),protocol=r['summary'].get('research_protocol'))
            counts['pass' if verdict else 'fail']+=1
    choices=[]
    for k,bucket in groups.items():
        yes=[v for v in bucket.values() if v['ok']]
        no=[v for v in bucket.values() if not v['ok']]
        if not yes or not no:continue
        choices.append(dict(key=k,yes=yes,no=no))
    choices.sort(key=lambda c:(bool(c['yes'][0]['input_sha']),min(len(c['yes']),len(c['no']))),reverse=True)
    return dict(leader=leader,counts=counts,groups=len(groups),contrasts=choices)
if __name__=='__main__':
    d=scan()
    (ROOT/'trials/logic-fork/siblings.json').write_text(json.dumps(d,indent=2))
    print(d['counts'],d['groups'],len(d['contrasts']))
    for c in d['contrasts'][:10]:print(c['yes'][0]['case'],len(c['yes']),len(c['no']),c['yes'][0]['id'],c['no'][0]['id'])

