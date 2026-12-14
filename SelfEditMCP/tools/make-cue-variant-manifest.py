import json
from pathlib import Path

src = json.loads(Path('trials/manifests/cue-transfer-linguini-probe.json').read_text(encoding='utf-8'))
cue = '\nAfter the reasoning, write the final answer inside \\boxed{} on its own line.'
for group in src['groups']:
    for case in group['cases']:
        case['input']['prompt'] = case['input']['prompt'] + cue
        case['id'] = case['id'].replace('-plain', '-cue')
        case['source']['grader'] = 'exact_answer unchanged; prompt carries declared answer cue'
src['name'] = 'cue-variant-linguini'
out = Path('trials/manifests/cue-variant-linguini.json')
out.write_text(json.dumps(src, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, [c['id'] for g in src['groups'] for c in g['cases']])