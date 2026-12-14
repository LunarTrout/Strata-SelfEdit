import json

d = json.load(open('trials/evolution/plan-l10.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 3, 'rank': 1, 'rate': 0.05}]
child['seed'] = 277
child['operator'] = 'qsa-l3-single'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Does this attention site alone move a leg on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this site.'
json.dump(d, open('trials/evolution/plan-l3.json', 'w', encoding='utf-8'), indent=2)
print('ok')