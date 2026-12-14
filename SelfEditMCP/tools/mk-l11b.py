import json

d = json.load(open('trials/evolution/plan-l3.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 11, 'rank': 1, 'rate': 0.05}]
child['seed'] = 281
child['operator'] = 'gdn-l11-single'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Does this recurrent site move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this site.'
json.dump(d, open('trials/evolution/plan-l11b.json', 'w', encoding='utf-8'), indent=2)
print('ok')