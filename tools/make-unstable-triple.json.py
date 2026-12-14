import json

src = json.load(open('bench/bbeh23.json', encoding='utf-8'))
by_id = {c['id']: c for c in src['cases']}
target = by_id['dyck_languages-0']
control = by_id['linguini-0']


def entry(case, name, regression=False):
    return {
        'id': name,
        'case_key': case['id'] + '-' + name + '-strict',
        'driver': 'pi_prompt',
        'prompt': case.get('input') or case.get('prompt'),
        'regression': regression,
        'graders': [{'id': 'exact_answer', 'answer': case.get('target') or case.get('answer')}],
        'max_tokens': 16384,
        'reasoning_effort': 'max',
        'wall': 16384,
        'held_out': False,
        'fresh_replay': True,
    }


groups = [{
    'group_id': 'unstable-triple',
    'cases': [entry(target, 'dyck-0-r0'), entry(target, 'dyck-0-r1'), entry(control, 'linguini-control', True)],
}]
manifest = {
    'name': 'fresh-unstable-triple',
    'budget': 400000,
    'reasoning_effort': 'max',
    'promotion': 'diagnostic',
    'groups': groups,
}
path = 'trials/manifests/fresh-unstable-triple.json'
json.dump(manifest, open(path, 'w', encoding='utf-8'), indent=2)
print('wrote', path)