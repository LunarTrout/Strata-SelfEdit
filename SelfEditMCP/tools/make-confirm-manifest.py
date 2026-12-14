"""Independent confirmation set for a winning candidate: different files, same declared condition."""
import json
from pathlib import Path

src = Path('bench/bbeh23b.json')
d = json.load(open(src, encoding='utf-8'))
lst = d.get('cases') if isinstance(d, dict) else d
cases = [c for c in (lst or []) if isinstance(c, dict) and c.get('input') and c.get('target') is not None]
cases = cases[:6]

suffix = '\nReply with only the final value, nothing else.'
groups = [{'id': 'g0', 'cases': [{
    'id': c['id'], 'family': 'confirm-independent', 'held_out': False, 'fresh_replay': True,
    'source': {'dataset': 'BIG-Bench Extra Hard', 'revision': 'arXiv 2502.19187v2', 'id': c['id'],
               'grader': 'exact_answer unchanged; prompt requests the value only',
               'url': 'https://arxiv.org/abs/2502.19187'},
    'driver': {'id': 'pi_prompt', 'version': '1'},
    'oracle': {'answer': str(c['target'])},
    'graders': [{'id': 'exact_answer'}], 'max_tokens': 2048, 'reasoning_effort': 'xhigh',
    'input': {'prompt': c['input'] + suffix},
} for c in cases]}]

manifest = {'name': 'confirm-independent-6', 'promotion': 'diagnostic', 'reasoning_effort': 'xhigh',
            'budget': {'max_total_tokens': 40000}, 'groups': groups}
out = Path('trials/manifests/confirm-independent-6.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, [c['id'] for c in cases])