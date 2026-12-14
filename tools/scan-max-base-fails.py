"""Tally counted-trial legs that ran at max effort, split by base verdict."""
import glob
import json

fails = 0
passes = 0
per_case = {}
for path in sorted(glob.glob('trials/*/result.json')):
    try:
        d = json.load(open(path, encoding='utf-8-sig'))
    except Exception:
        continue
    for p in d.get('pairs') or []:
        params = p.get('params') or {}
        effort = params.get('reasoning_effort') or (params.get('plan') or {}).get('reasoning_effort')
        if effort != 'max':
            continue
        base = p.get('base') or {}
        reasoning = (base.get('usage') or {}).get('completion_tokens_details', {}).get('reasoning_tokens')
        verdict = p.get('verdict')
        case = p.get('case')
        rec = per_case.setdefault(case, {'fail': 0, 'pass': 0, 'other': 0})
        if verdict == 'fail':
            rec['fail'] += 1
            fails += 1
        elif verdict == 'win' or (p.get('candidate') and p.get('verdict')):
            rec['other'] += 1
        else:
            rec['pass'] += 1
            passes += 1

print('max-effort pairs: fail=%d other=%d pass=%d' % (fails, sum(r['other'] for r in per_case.values()), passes))
for case, r in sorted(per_case.items(), key=lambda kv: -kv[1]['fail']):
    print('%-28s %s' % (case, r))