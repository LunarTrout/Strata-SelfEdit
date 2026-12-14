import json

d = json.load(open('trials/evolution/plan-l6.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 4, 'rank': 1, 'rate': 0.05}]
child['seed'] = 229
child['operator'] = 'gdn-l4-single'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Does an even earlier recurrent site move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this site.'
json.dump(d, open('trials/evolution/plan-l4.json', 'w', encoding='utf-8'), indent=2)
print('ok')