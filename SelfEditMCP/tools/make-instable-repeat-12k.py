import json

src = json.load(open('trials/manifests/arc2-budget-12k.json', encoding='utf-8-sig'))
src['max_tokens'] = 12000
target = 'arc-0bb8deee'
groups = src['groups']
new_groups = []
for g in groups:
    cases = []
    for c in g['cases']:
        if c['id'] == target:
            a = dict(c); a['id'] = target + '-r0'
            b = dict(c); b['id'] = target + '-r1'
            cases += [a, b]
        else:
            cases.append(c)
    g['cases'] = cases
    new_groups.append(g)
src['groups'] = new_groups
json.dump(src, open('trials/manifests/instable-repeat-12k.json', 'w', encoding='utf-8'), indent=2)
print('wrote', [c['id'] for c in new_groups[0]['cases']])