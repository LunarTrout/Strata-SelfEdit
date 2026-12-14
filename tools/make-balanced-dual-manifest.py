import json
from pathlib import Path

ROOT = Path('.')
want = ['word_sorting-0', 'web_of_lies-1', 'linguini-0', 'dyck_languages-0',
        'boardgame_qa-0', 'time_arithmetic-0']
cases = {}
for f in sorted(ROOT.glob('bench/*.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in want and c.get('input') and c.get('target') is not None:
            cases.setdefault(c['id'], c)

manifest = {
    'name': 'balanced-dual-baseline',
    'promotion': 'diagnostic',
    'reasoning_effort': 'max',
    'budget': {'max_total_tokens': 150000},
    'groups': [{
        'id': 'bal-g0',
        'cases': [{
            'id': cid,
            'family': 'BBEH-balanced',
            'held_out': False,
            'fresh_replay': True,
            'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
                       'grader': 'declared dual: exact_answer plus boxed regex; target unchanged',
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
out = ROOT / 'trials' / 'manifests' / 'balanced-dual-baseline.json'
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, 'cases', len(manifest['groups'][0]['cases']), sorted(cases))