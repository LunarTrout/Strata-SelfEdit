import json
from pathlib import Path

d = json.loads(Path('trials/manifests/short-answer-wide-10.json').read_text(encoding='utf-8'))
d['name'] = 'maxwide-10'
d['reasoning_effort'] = 'max'
for group in d['groups']:
    for case in group['cases']:
        case['reasoning_effort'] = 'max'
d['budget'] = {'max_total_tokens': 120000}
out = Path('trials/manifests/maxwide-10.json')
out.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, len(d['groups'][0]['cases']), d['groups'][0]['cases'][0]['reasoning_effort'])