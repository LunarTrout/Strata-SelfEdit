"""Wider short-answer passing inventory: same declared condition, more cases per family."""
import json
from pathlib import Path

want = ['word_sorting-0', 'word_sorting-1', 'time_arithmetic-0', 'time_arithmetic-1',
        'web_of_lies-0', 'boolean_expressions-0', 'dyck_languages-0', 'boardgame_qa-0',
        'disambiguation_qa-0', 'hyperbaton-0']
cases = {}
for name in ('bbeh-hard.json', 'bbeh23.json'):
    path = Path('bench') / name
    if not path.is_file():
        continue
    d = json.load(open(path, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in want and c['id'] not in cases:
            cases[c['id']] = c

suffix = '\nReply with only the final value, nothing else.'
groups = [{'id': 'g0', 'cases': [{
    'id': cid, 'family': 'short-answer-wide', 'held_out': False, 'fresh_replay': True,
    'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
               'grader': 'exact_answer unchanged; prompt requests the value only',
               'url': 'https://arxiv.org/abs/2502.19187'},
    'driver': {'id': 'pi_prompt', 'version': '1'},
    'oracle': {'answer': str(cases[cid]['target'])},
    'graders': [{'id': 'exact_answer'}], 'max_tokens': 2048, 'reasoning_effort': 'xhigh',
    'input': {'prompt': cases[cid]['input'] + suffix},
} for cid in want if cid in cases]}]

manifest = {'name': 'short-answer-wide-10', 'promotion': 'diagnostic', 'reasoning_effort': 'xhigh',
            'budget': {'max_total_tokens': 60000}, 'groups': groups}
out = Path('trials/manifests/short-answer-wide-10.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, len(cases), sorted(cases))