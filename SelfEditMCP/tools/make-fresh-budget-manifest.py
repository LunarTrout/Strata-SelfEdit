import json
from pathlib import Path

want = {'web_of_lies-0': 'bbeh-hard', 'word_sorting-1': 'bbeh-hard', 'boolean_expressions-0': 'bbeh-hard'}
cases = {}
for name in ('bbeh-hard.json',):
    d = json.load(open(Path('bench') / name, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in want:
            cases[c['id']] = c

manifest = {
    'name': 'fresh-three-budget8k',
    'promotion': 'diagnostic',
    'reasoning_effort': 'max',
    'budget': {'max_total_tokens': 120000},
    'groups': [{
        'id': 'g0',
        'cases': [{
            'id': cid,
            'family': 'BBEH-fresh-8k',
            'held_out': False,
            'fresh_replay': True,
            'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
                       'grader': 'exact_answer on unchanged target; boxed extraction measured offline as declared diagnostic',
                       'url': 'https://arxiv.org/abs/2502.19187'},
            'driver': {'id': 'pi_prompt', 'version': '1'},
            'oracle': {'answer': str(cases[cid]['target']), 'pattern': r'\\boxed\{([^}]*)\}'},
            'graders': [{'id': 'exact_answer'}],
            'max_tokens': 8192,
            'reasoning_effort': 'max',
            'input': {'prompt': cases[cid]['input'] + '\nAfter the reasoning, write the final answer inside \\boxed{} on its own line.'},
        } for cid in want if cid in cases],
    }],
}
out = Path('trials/manifests/fresh-three-budget8k.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, sorted(cases), [len(g['cases']) for g in manifest['groups']])