import json

d = json.load(open('trials/evolution/plan-l4.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 5, 'rank': 1, 'rate': 0.05}, {'layer': 7, 'rank': 1, 'rate': 0.05}]
child['seed'] = 233
child['operator'] = 'l5-l7-pair-fresh'
child['prediction'] = 'Both target legs flip with the control intact.'
d['question'] = 'Does pairing the lead recurrent site with an early attention site produce two wins?'
d['falsifier'] = 'Fewer flips or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l5-l7.json', 'w', encoding='utf-8'), indent=2)
print('ok')