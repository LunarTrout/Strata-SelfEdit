import json

src = json.load(open('trials/manifests/repro-fail-12k.json', encoding='utf-8-sig'))
groups = src['groups']
hard = json.load(open('trials/manifests/arc2-training-17-4-30000.json', encoding='utf-8-sig'))
target_case = None
for g in hard['groups']:
    for c in g['cases']:
        if c['id'] == 'arc-09629e4f':
            target_case = c
control = None
for g in src['groups']:
    for c in g['cases']:
        if c['id'] == 'arc-0b17323b':
            control = c
assert target_case and control, 'missing sourced cases'
a = dict(target_case); a['id'] = 'arc-09629e4f-r0'
b = dict(target_case); b['id'] = 'arc-09629e4f-r1'
src['groups'][0]['cases'] = [a, b, control]
json.dump(src, open('trials/manifests/hard-fail-12k.json', 'w', encoding='utf-8'), indent=2)
print('wrote', [c['id'] for c in src['groups'][0]['cases']], 'max_tokens', src['max_tokens'])