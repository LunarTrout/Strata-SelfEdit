"""Split the wide cue set into survival-sized chunks (long bundles die on this engine)."""
import json
from pathlib import Path

cases = []
seen = set()
for name in ('bbeh-hard.json', 'bbeh23.json'):
    path = Path('bench') / name
    if not path.is_file():
        continue
    d = json.load(open(path, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('input') and c.get('target') is not None and c['id'] not in seen:
            cases.append(c)
            seen.add(c['id'])

cue = '\nAfter the reasoning, write the final answer inside \\boxed{} on its own line.'
size = 5
paths = []
for i in range(0, len(cases), size):
    chunk = cases[i:i + size]
    groups = [{'id': f'g{i}', 'cases': [{
        'id': c['id'], 'family': 'wide-cue-chunk', 'held_out': False, 'fresh_replay': True,
        'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': c['id'],
                   'grader': 'exact_answer unchanged; cue prompt declared, boxed regrade offline',
                   'url': 'https://arxiv.org/abs/2502.19187'},
        'driver': {'id': 'pi_prompt', 'version': '1'},
        'oracle': {'answer': str(c['target']), 'pattern': r'\\boxed\{([^}]*)\}'},
        'graders': [{'id': 'exact_answer'}], 'max_tokens': 8192, 'reasoning_effort': 'max',
        'input': {'prompt': c['input'] + cue},
    } for c in chunk]}]
    manifest = {'name': f'wide-cue-chunk-{i//size}', 'promotion': 'diagnostic',
                'reasoning_effort': 'max', 'budget': {'max_total_tokens': 60000}, 'groups': groups}
    out = Path('trials/manifests') / f'wide-cue-chunk-{i//size}.json'
    out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
    paths.append((out.name, [c['id'] for c in chunk]))

print('chunks:', len(paths))
for name, ids in paths:
    print(name, ids)