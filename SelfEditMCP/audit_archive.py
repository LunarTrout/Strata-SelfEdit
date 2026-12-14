"""Read-only public training audit. Never execute graders or emit their labels."""
import ast,json
from collections import defaultdict,Counter
import research_gate as g,iteration,trials_runner as r
from decision_audit import classify

def literal_check(code):
    # Only a direct JSON file load followed by a literal equality assertion.
    module=ast.parse(code)
    for stmt in module.body:
        if isinstance(stmt,ast.Assign) and len(stmt.targets)==1 and isinstance(stmt.targets[0],ast.Name):
            call=stmt.value
            if not isinstance(call,ast.Call) or ast.unparse(call.func)!='json.loads' or len(call.args)!=1:continue
            read=call.args[0]
            if not isinstance(read,ast.Call) or not isinstance(read.func,ast.Attribute) or read.func.attr!='read_text':continue
            f=read.func.value
            if not isinstance(f,ast.Call) or ast.unparse(f.func)!='pathlib.Path' or len(f.args)!=1:continue
            path=ast.literal_eval(f.args[0])
            test=module.body[-1]
            if not isinstance(test,ast.Assert):continue
            expr=test.test
            if not isinstance(expr,ast.Compare) or len(expr.ops)!=1 or not isinstance(expr.ops[0],ast.Eq) or ast.unparse(expr.left)!=stmt.targets[0].id:continue
            if any(not isinstance(node,ast.Assert) for node in module.body[module.body.index(stmt)+1:]):continue
            return path,json.dumps(ast.literal_eval(expr.comparators[0]),allow_nan=False)
    raise ValueError('unsupported grader')

def audit():
    leader=g.load(g.ROOT/'leader.json')
    if leader.get('adapter_id'):raise ValueError('Bare-only audit')
    groups=defaultdict(list);skipped=Counter()
    for f in g.ROOT.glob('trials/*/result.json'):
        d=g.load(f)
        if not d.get('baseline') or d['summary'].get('identity',{}).get('trial_runtime')!=leader['trial_runtime']:continue
        p,s=iteration.trial(f.parent.name)
        if s.get('target_parent'):continue
        rows={x['case']:x for x in g.records(s)}
        for b in d['baseline']:
            row=rows[b['case']];source=row.get('source') or {}
            if row.get('held_out') or '/training/' not in source.get('url','') or b['verdict']!='fail' or not g.source_key(row):continue
            if row['input'].get('resume_messages') or b['params'].get('reasoning_effort')!='max':continue
            leg=g.load(r.leg_artifact(p,row['case'],'base'))
            if any(leg.get(k) for k in ('cached','error','budget_wall','truncated','contract_budget_exhausted')) or not leg.get('adapter_ok') or leg.get('finish')!='stop':
                skipped['not_clean']+=1;continue
            try:path,expected=literal_check(row['oracle']['tests_code'])
            except (ValueError,TypeError,SyntaxError,KeyError):skipped['unsupported']+=1;continue
            mode=classify(leg.get('files',{}).get(path),expected)
            groups[mode].append(dict(source=g.source_key(row),trial=p.name,case=row['case']))
    return dict(scope='Development failures only, unique source counts overlap. No accuracy estimate.',skipped=skipped,groups={k:dict(attempts=len(v),tasks=len({x['source'] for x in v}),examples=list({x['source']:x for x in v}.values())) for k,v in groups.items()})
if __name__=='__main__':print(json.dumps(audit()))

