import json

d = json.load(open('trials/evolution/plan-l33-d.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 34, 'rank': 1, 'rate': 0.05}]
child['seed'] = 521
child['operator'] = 'gdn-l34-single'
child['prediction'] = 'One target leg wins with the retained control held.'
d['question'] = 'Does this deep recurrent site flip a leg on the goal?'
d['falsifier'] = 'No flip or a lost control closes this site.'
json.dump(d, open('trials/evolution/plan-l34b.json', 'w', encoding='utf-8'), indent=2)
print('ok')