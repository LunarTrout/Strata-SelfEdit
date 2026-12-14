import json
from pathlib import Path

want = ['web_of_lies-0', 'boolean_expressions-0']
cases = {}
for name in ('bbeh-hard.json', 'bbeh23.json'):
    path = Path('bench') / name
    d = json.load(open(path, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in want and c.get('input') and c.get('target') is not None:
            cases.setdefault(c['id'], c)

manifest = {
    'name': 'fresh-two-proof-check',
    'promotion': 'diagnostic',
    'reasoning_effort': 'max',
    'budget': {'max_total_tokens': 40000},
    'groups': [{
        'id': 'g0',
        'cases': [{
            'id': cid,
            'family': 'BBEH-fresh-two',
            'held_out': False,
            'fresh_replay': True,
            'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
                       'grader': 'exact_answer on unchanged target; declared boxed extraction measured offline',
                       'url': 'https://arxiv.org/abs/2502.19187'},
            'driver': {'id': 'pi_prompt', 'version': '1'},
            'oracle': {'answer': str(cases[cid]['target']), 'pattern': r'\\boxed\{([^}]*)\}'},
            'graders': [{'id': 'exact_answer'}],
            'max_tokens': int(cases[cid].get('max_tokens') or 4096),
            'reasoning_effort': 'max',
            'input': {'prompt': cases[cid]['input'] + '\nAfter the reasoning, write the final answer inside \\boxed{} on its own line.'},
        } for cid in want if cid in cases],
    }],
}
out = Path('trials/manifests/fresh-two-proof-check.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, sorted(cases))