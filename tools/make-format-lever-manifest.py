"""Declared format-lever measurement: cue prompt + final_line grader on the seven bbeh-hard cases.

The target is unchanged; only the declared extraction rule differs from strict exact_answer, so both
numbers can be reported for the same model and budget.
"""
import json
from pathlib import Path

d = json.load(open(Path('bench/bbeh-hard.json'), encoding='utf-8'))
lst = d.get('cases') if isinstance(d, dict) else d
cases = [c for c in lst if isinstance(c, dict) and c.get('input') and c.get('target') is not None]

groups = [{'id': 'g0', 'cases': [{
    'id': c['id'], 'family': 'format-lever', 'held_out': False, 'fresh_replay': True,
    'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': c['id'],
               'grader': 'declared final_line extraction with cue prompt; target unchanged',
               'url': 'https://arxiv.org/abs/2502.19187'},
    'driver': {'id': 'pi_prompt', 'version': '1'},
    'oracle': {'answer': str(c['target']), 'pattern': r'\\boxed\{([^}]*)\}'},
    'graders': [{'id': 'final_line'}], 'max_tokens': 8192, 'reasoning_effort': 'max',
    'input': {'prompt': c['input'] + '\nAfter the reasoning, write the final answer inside \\boxed{} on its own line.'},
} for c in cases]}]

manifest = {'name': 'format-lever-7k', 'promotion': 'diagnostic', 'reasoning_effort': 'max',
            'budget': {'max_total_tokens': 120000}, 'groups': groups}
out = Path('trials/manifests/format-lever-7k.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, len(cases))