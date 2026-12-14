"""Mixed-outcome manifest: cases whose base legs passed under current-runtime screening.

A candidate that flips some of them yields a reproducible failure alongside a passing control inside
ONE trial, which is what contrast_cycle.mine needs for a clean contrast.
"""
import json
from pathlib import Path

want = ['boardgame_qa-0', 'dyck_languages-0', 'disambiguation_qa-0', 'boolean_expressions-0']
cases = {}
d = json.load(open(Path('bench/bbeh23.json'), encoding='utf-8'))
lst = d.get('cases') if isinstance(d, dict) else d
for c in (lst or []):
    if isinstance(c, dict) and c.get('id') in want:
        cases[c['id']] = c

groups = [{'id': 'g0', 'cases': [{
    'id': cid, 'family': 'mixed-outcome', 'held_out': False, 'fresh_replay': True,
    'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
               'grader': 'exact_answer unchanged', 'url': 'https://arxiv.org/abs/2502.19187'},
    'driver': {'id': 'pi_prompt', 'version': '1'},
    'oracle': {'answer': str(cases[cid]['target'])},
    'graders': [{'id': 'exact_answer'}], 'max_tokens': 8192, 'reasoning_effort': 'xhigh',
    'input': {'prompt': cases[cid]['input']},
} for cid in want if cid in cases]}]

manifest = {'name': 'mixed-outcome-4', 'promotion': 'diagnostic', 'reasoning_effort': 'xhigh',
            'budget': {'max_total_tokens': 80000}, 'groups': groups}
out = Path('trials/manifests/mixed-outcome-4.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, sorted(cases))