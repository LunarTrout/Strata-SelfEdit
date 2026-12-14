import json

d = json.load(open('trials/evolution/plan-l5-r10.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 5, 'rank': 1, 'rate': 0.05, 'method': 'ridge'}]
child['seed'] = 197
child['operator'] = 'gdn-l5-ridge'
child['prediction'] = 'Both target legs flip with the control intact.'
d['question'] = 'Does the protected fit at the promising recurrent site reproduce two wins?'
d['falsifier'] = 'Fewer flips or a lost control closes this method there.'
json.dump(d, open('trials/evolution/plan-l5-ridge.json', 'w', encoding='utf-8'), indent=2)
print('ok')