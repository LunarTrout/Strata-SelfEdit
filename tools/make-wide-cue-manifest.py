"""Wide baseline with the declared answer cue, for measuring the format lever across families."""
import json
from pathlib import Path

cases = []
for name in ('bbeh-hard.json', 'bbeh23.json'):
    path = Path('bench') / name
    if not path.is_file():
        continue
    d = json.load(open(path, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('input') and c.get('target') is not None and c['id'] not in {x['id'] for x in cases}:
            cases.append(c)

groups = [{'id': 'g0', 'cases': [{
    'id': c['id'], 'family': 'wide-cue', 'held_out': False, 'fresh_replay': True,
    'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': c['id'],
               'grader': 'exact_answer unchanged; cue prompt declared, boxed regrade offline',
               'url': 'https://arxiv.org/abs/2502.19187'},
    'driver': {'id': 'pi_prompt', 'version': '1'},
    'oracle': {'answer': str(c['target']), 'pattern': r'\\boxed\{([^}]*)\}'},
    'graders': [{'id': 'exact_answer'}], 'max_tokens': 8192, 'reasoning_effort': 'max',
    'input': {'prompt': c['input'] + '\nAfter the reasoning, write the final answer inside \\boxed{} on its own line.'},
} for c in cases]}]

manifest = {'name': 'wide-cue-baseline', 'promotion': 'diagnostic', 'reasoning_effort': 'max',
            'budget': {'max_total_tokens': 400000}, 'groups': groups}
out = Path('trials/manifests/wide-cue-baseline.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, 'cases', len(cases))