"""Short-answer manifest: strict exact_answer can only pass when the leg stops after the value.

Archive legs that passed did so with short outputs; at 8192 budget the model keeps reasoning and the
full output never equals the target.  Prompt asks for the value only; targets and graders unchanged.
"""
import json
from pathlib import Path

want = {'word_sorting-0': 'bbeh-hard', 'dyck_languages-0': 'bbeh23', 'time_arithmetic-1': 'bbeh-hard'}
cases = {}
for name in ('bbeh-hard.json', 'bbeh23.json'):
    d = json.load(open(Path('bench') / name, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in want and c['id'] not in cases:
            cases[c['id']] = c

suffix = '\nReply with only the final value, nothing else.'
groups = [{'id': 'g0', 'cases': [{
    'id': cid, 'family': 'short-answer', 'held_out': False, 'fresh_replay': True,
    'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
               'grader': 'exact_answer unchanged; prompt requests the value only',
               'url': 'https://arxiv.org/abs/2502.19187'},
    'driver': {'id': 'pi_prompt', 'version': '1'},
    'oracle': {'answer': str(cases[cid]['target'])},
    'graders': [{'id': 'exact_answer'}], 'max_tokens': 2048, 'reasoning_effort': 'xhigh',
    'input': {'prompt': cases[cid]['input'] + suffix},
} for cid in want if cid in cases]}]

manifest = {'name': 'short-answer-3', 'promotion': 'diagnostic', 'reasoning_effort': 'xhigh',
            'budget': {'max_total_tokens': 20000}, 'groups': groups}
out = Path('trials/manifests/short-answer-3.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, sorted(cases))