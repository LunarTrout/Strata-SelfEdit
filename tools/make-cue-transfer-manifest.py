"""Paired manifest for the weakest families: same cases, candidate leg adds the declared answer cue.

No adapter and no oracle change: the only difference is the prompt suffix, which the literature says
is worth +7-8 pp on small thinking models (format tax).  Both numbers are reported.
"""
import json
from pathlib import Path

want = ['linguini-0', 'linguini-1', 'probe-1-r0', 'probe-1-r1']
cases = {}
for name in ('bbeh23.json', 'bbeh23b.json', 'fail3.json', 'bbeh-hard.json'):
    path = Path('bench') / name
    if not path.is_file():
        continue
    d = json.load(open(path, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in want:
            cases.setdefault(c['id'], c)

groups = [{
    'id': 'plain',
    'cases': [{
        'id': cid + '-plain', 'family': 'cue-transfer', 'held_out': False, 'fresh_replay': True,
        'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
                   'grader': 'exact_answer unchanged', 'url': 'https://arxiv.org/abs/2502.19187'},
        'driver': {'id': 'pi_prompt', 'version': '1'},
        'oracle': {'answer': str(cases[cid]['target'])},
        'graders': [{'id': 'exact_answer'}], 'max_tokens': 8192, 'reasoning_effort': 'max',
        'input': {'prompt': cases[cid]['input']},
    } for cid in want if cid in cases],
}]
manifest = {'name': 'cue-transfer-linguini-probe', 'promotion': 'diagnostic',
            'reasoning_effort': 'max', 'budget': {'max_total_tokens': 120000}, 'groups': groups}
out = Path('trials/manifests/cue-transfer-linguini-probe.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, sorted(cases))