"""Manifest for a candidate pair on cases that passed base legs under current-runtime screening.

Purpose: produce a reproducible failure plus a separate passing control so paired_states.collect can
mine a clean contrast.  Targets and graders come unchanged from the bench files.
"""
import json
from pathlib import Path

want = ['boardgame_qa-0', 'dyck_languages-0', 'disambiguation_qa-0']
cases = {}
for name in ('bbeh23.json',):
    d = json.load(open(Path('bench') / name, encoding='utf-8'))
    lst = d.get('cases') if isinstance(d, dict) else d
    for c in (lst or []):
        if isinstance(c, dict) and c.get('id') in want:
            cases[c['id']] = c

groups = [{'id': 'g0', 'cases': [{
    'id': cid, 'family': 'contrast-source', 'held_out': False, 'fresh_replay': True,
    'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': cid,
               'grader': 'exact_answer unchanged', 'url': 'https://arxiv.org/abs/2502.19187'},
    'driver': {'id': 'pi_prompt', 'version': '1'},
    'oracle': {'answer': str(cases[cid]['target'])},
    'graders': [{'id': 'exact_answer'}], 'max_tokens': 8192, 'reasoning_effort': 'xhigh',
    'input': {'prompt': cases[cid]['input']},
} for cid in want if cid in cases]}]

manifest = {'name': 'contrast-source-3', 'promotion': 'diagnostic', 'reasoning_effort': 'xhigh',
            'budget': {'max_total_tokens': 60000}, 'groups': groups}
out = Path('trials/manifests/contrast-source-3.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, sorted(cases))