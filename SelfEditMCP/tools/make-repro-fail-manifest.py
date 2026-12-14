import json

src = json.load(open('trials/manifests/instable-repeat-12k.json', encoding='utf-8-sig'))
target = 'arc-0c786b71'
keep = ['arc-0b17323b']
groups = src['groups']
new_cases = []
for g in groups:
    for c in g['cases']:
        if c['id'] == target:
            for i in range(3):
                d = dict(c); d['id'] = '%s-r%d' % (target, i)
                new_cases.append(d)
        elif c['id'] in keep:
            new_cases.append(c)
groups[0]['cases'] = new_cases
json.dump(src, open('trials/manifests/repro-fail-12k.json', 'w', encoding='utf-8'), indent=2)
print('wrote', [c['id'] for c in new_cases])