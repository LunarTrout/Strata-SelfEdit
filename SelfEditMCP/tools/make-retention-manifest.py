"""Retention probe: three cases whose base legs pass most often in the archive.

A candidate must not break these; a both-failed inventory cannot show harm or gain at all.
Targets unchanged, no cue added (same prompt shape as the archive legs).
"""
import json
from pathlib import Path

want = ['dyck_languages-0', 'hyperbaton-0', 'boolean_expressions-0']
cases = {}
for name in ('bbeh23.json', 'bbeh-hard.json'):
    path = Path('bench') / name
    if not path.is_file():
        continue
    d = json.load(open(path, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in want and c['id'] not in cases:
            cases[c['id']] = c

groups = [{'id': 'g0', 'cases': [{
    'id': cid, 'family': 'retention-probe', 'held_out': False, 'fresh_replay': True,
    'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
               'grader': 'exact_answer unchanged', 'url': 'https://arxiv.org/abs/2502.19187'},
    'driver': {'id': 'pi_prompt', 'version': '1'},
    'oracle': {'answer': str(cases[cid]['target'])},
    'graders': [{'id': 'exact_answer'}], 'max_tokens': 8192, 'reasoning_effort': 'max',
    'input': {'prompt': cases[cid]['input']},
} for cid in want if cid in cases]}]

manifest = {'name': 'retention-probe-3', 'promotion': 'diagnostic', 'reasoning_effort': 'max',
            'budget': {'max_total_tokens': 60000}, 'groups': groups}
out = Path('trials/manifests/retention-probe-3.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, sorted(cases))