"""Build the three bundles the runner actually accepts, in order, so a mechanism is screened once.

Measured constraints (see docs/QWEN-LESSONS.md entry 17):
  * bundle needs experiment.source_family;
  * capability promotion needs >=1 held_out case;
  * candidate run must name experiment.local_trial = an earlier DIAGNOSTIC trial of the same
    adapter/bundle on the current runtime, else "Local evidence must use the same parent,
    candidate, runtime and current grading";
  * budget.max_total_tokens must be an int; cases need a supported driver at bundle level.
"""
import json
import sys


def main(manifest_path, adapter, baseline_id=None, diagnostic_id=None):
    m = json.loads(open(manifest_path, encoding='utf-8-sig').read().lstrip('\ufeff'))
    family = (m.get('experiment') or {}).get('source_family', 'BIG-Bench Extra Hard')
    base = {'name': m['name'], 'driver': 'prompt', 'budget': {'max_total_tokens': m.get('max_tokens', 8192)},
            'reasoning_effort': 'xhigh', 'groups': m['groups'], 'experiment': {'source_family': family}}
    out = {'step1_baseline': dict(base), 'step2_diagnostic': dict(base, promotion='diagnostic')}
    if baseline_id:
        out['step1_baseline']['baseline_hint'] = baseline_id
    if diagnostic_id:
        out['step3_capability'] = dict(base, promotion='capability',
                                       experiment={'source_family': family, 'local_trial': diagnostic_id})
    else:
        out['note'] = 'step3 needs step2 trial id'
    return out


if __name__ == '__main__':
    print(json.dumps(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None,
                          sys.argv[3] if len(sys.argv) > 3 else None,
                          sys.argv[4] if len(sys.argv) > 4 else None), indent=1)[:1500])