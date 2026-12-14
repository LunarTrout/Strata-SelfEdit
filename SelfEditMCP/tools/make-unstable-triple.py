import json

src = {c['id']: c for c in json.load(open('bench/bbeh23.json', encoding='utf-8'))['cases']}
hard = {c['id']: c for c in json.load(open('bench/bbeh-hard.json', encoding='utf-8'))['cases']}


def case_of(entry, name, index, regression, dataset, url):
    return {
        'id': name,
        'case_key': entry['id'] + '-strict-' + str(index),
        'family': 'bbeh',
        'held_out': False,
        'regression': regression,
        'fresh_replay': True,
        'input': {'prompt': entry['input']},
        'source': {'dataset': dataset, 'id': entry['id'], 'url': url,
                   'grader': 'exact answer from bench target'},
        'oracle': {'answer': entry['target']},
        'task': 'bbeh_' + entry['id'].rsplit('-', 1)[0],
        'max_tokens': 16384,
        'reasoning_effort': 'max',
        'graders': [{'id': 'exact_answer'}],
    }


target = src['dyck_languages-0']
control = hard['word_sorting-0']
url = 'https://arxiv.org/abs/2502.19187'
cases = [
    case_of(target, 'dyck-0-r0', 0, False, 'BIG-Bench Extra Hard', url),
    case_of(target, 'dyck-0-r1', 1, False, 'BIG-Bench Extra Hard', url),
    case_of(control, 'word-sorting-control', 2, True, 'BIG-Bench Extra Hard', url),
]
manifest = {
    'name': 'fresh-unstable-triple',
    'promotion': 'diagnostic',
    'reasoning_effort': 'max',
    'budget': {'max_total_tokens': 65536},
    'groups': [{
        'id': 'unstable-g0',
        'defaults': {'driver': {'id': 'prompt', 'version': '1'}},
        'cases': cases,
    }],
}
path = 'trials/manifests/fresh-unstable-triple.json'
json.dump(manifest, open(path, 'w', encoding='utf-8'), indent=1)
print('wrote', path, cases[2]['oracle']['answer'])