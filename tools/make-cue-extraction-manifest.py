import json
from pathlib import Path

ROOT = Path('.')
targets = ['web_of_lies-0', 'word_sorting-1', 'boardgame_qa-0']
CUE = '\nAfter the reasoning, write the final answer inside \\boxed{} on its own line.'
cases = {}
for f in sorted(ROOT.glob('bench/*.json')):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in targets and c.get('input'):
            cases.setdefault(c['id'], c)

manifest = {
    'name': 'cue-extraction-diagnostic',
    'promotion': 'diagnostic',
    'reasoning_effort': 'max',
    'budget': {'max_total_tokens': 120000},
    'groups': [{
        'id': 'cue-x-g0',
        'cases': [{
            'id': cid,
            'family': 'BBEH-cue-extraction',
            'held_out': False,
            'fresh_replay': True,
            'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
                       'grader': 'declared triple: exact_answer plus contains plus boxed regex; target unchanged',
                       'url': 'https://arxiv.org/abs/2502.19187'},
            'driver': {'id': 'pi_prompt', 'version': '1'},
            'oracle': {'answer': str(cases[cid]['target']),
                       'pattern': r'\\boxed\{([^}]*)\}'},
            'graders': [{'id': 'exact_answer'}, {'id': 'contains'}, {'id': 'regex'}],
            'max_tokens': int(cases[cid].get('max_tokens') or 4096),
            'reasoning_effort': 'max',
            'input': {'prompt': cases[cid]['input'] + CUE},
        } for cid in targets if cid in cases],
    }],
}
out = ROOT / 'trials' / 'manifests' / 'cue-extraction-diagnostic.json'
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, 'cases', len(manifest['groups'][0]['cases']))