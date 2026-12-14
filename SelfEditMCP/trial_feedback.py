"""Advisory routing only. Never grades, publishes, or changes the editor."""
import json,re,ast
from pathlib import Path
from collections import Counter

def format_signal(leg,graders):
    # Diagnostic only. Do not forgive noncompliance when grading or accepting an adapter.
    text=(leg.get('content') or '').strip()
    if not text or leg.get('error') or leg.get('budget_wall'):return False
    m=re.fullmatch(r'\\boxed\{([^{}\n]+)\}',text.splitlines()[-1].strip())
    if not m:return False
    for g in graders or []:
        if g.get('passed') or g.get('id')!='exact_answer':continue
        detail=g.get('detail','')
        if not detail.startswith('expected '):continue
        try:value=ast.literal_eval(detail[9:])
        except (ValueError,SyntaxError):continue
        if str(value).strip().casefold()==m[1].strip().casefold():return True
    return False

def feedback(pairs,work):
    flags=Counter()
    examples={}
    for pair in pairs or []:
        name=pair['case']
        verdict=pair['verdict']
        reasons=set()
        if (pair.get("base") or {}).get("cached"):reasons.add('cached')
        for side in ('base','candidate','confirm_base','confirm_candidate'):
            if side.startswith('confirm') and not pair.get('confirmation'):continue
            leg=pair.get(side) or {}
            f=Path(work)/(name+'.'+side+'.json')
            if f.parent==Path(work) and f.is_file():
                try:leg=json.loads(f.read_text(encoding="utf-8-sig"))
                except (ValueError,OSError):reasons.add('audit');continue
            if format_signal(leg,pair.get(side+'_graders') or (pair.get('graders') if side=='base' else None)):
                reasons.add('format')
            if leg.get('tool_budget_exhausted'):reasons.add('action_budget')
            elif leg.get('budget_wall'):reasons.add('generation_budget')
            if leg.get('error'):reasons.add('execution')
            for g in pair.get(side+'_graders') or []:
                if str(g.get('detail','')).startswith(('hidden tests timed out','could not run hidden tests:')):
                    reasons.add('grader')
        if any(str(g.get('detail','')).startswith(('hidden tests timed out','could not run hidden tests:'))
               for g in pair.get('graders') or []):reasons.add('grader')
        if verdict=='fail' and not reasons:reasons.add('fork')
        if verdict=='pass' and not reasons:reasons.add('retention')
        if verdict=='loss':reasons.add('regression')
        if not reasons:
            reasons.add(dict(error='execution',invalid='audit',budget_wall='generation_budget',
                             tie='retention',both_failed='fork',win='verify').get(verdict,'audit'))
        for k in reasons:
            flags[k]+=1
            examples.setdefault(k,name)
    rules=[
      ('regression','Reject this candidate. Locate first broken action on the passing parent. Protect it in the next fit.'),
      ('grader','Run grader alone against archived output and failing control. No weight inference.'),
      ('action_budget','Check max_steps and first rejected tool. Recalibrate on parent only before a new paired run.'),
      ('execution','Inspect failed leg error and tool history. Reproduce without a weight edit first.'),
      ('audit','Check proofs, reverse-order run and budget. No promotion.'),
      ('generation_budget','Check actual resolved per-case limits and termination. Establish a completed parent control before interpreting weights.'),
      ('cached','Cached baseline is reusable context only. For repeatability set fresh_replay=true.'),
      ('format','Separate output-contract errors from reasoning errors. Final boxed payload matched but strict answer failed. Keep the verdict unchanged.'),
      ('fork','Extract first verifiable error, replay a shorter branch. Require a correct sibling before fitting.'),
      ('verify','Check local evidence with research_gate.evidence before requesting fresh transfer. Never reuse exposed cases.'),
      ('retention','Keep this as a control. Select a different measured failure for the target.')]
    for k,msg in rules:
        if flags.get(k):
            return dict(route=k,case=examples[k],counts=dict(flags),action=msg)
    return dict(route='baseline',action='Check baseline verdict and limits before fitting.')

