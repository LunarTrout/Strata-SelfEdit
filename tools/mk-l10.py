import json

d = json.load(open('trials/evolution/plan-l9.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 10, 'rank': 1, 'rate': 0.05}]
child['seed'] = 251
child['operator'] = 'gdn-l10-single'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Does the last early recurrent site move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this region.'
json.dump(d, open('trials/evolution/plan-l10.json', 'w', encoding='utf-8'), indent=2)
print('ok')