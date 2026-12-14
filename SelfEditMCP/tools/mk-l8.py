import json

d = json.load(open('trials/evolution/plan-l4.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 8, 'rank': 1, 'rate': 0.05}]
child['seed'] = 239
child['operator'] = 'gdn-l8-single'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Does another early recurrent site move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this site.'
json.dump(d, open('trials/evolution/plan-l8.json', 'w', encoding='utf-8'), indent=2)
print('ok')