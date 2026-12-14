import json

d = json.load(open('trials/evolution/plan-l10-l5.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 10, 'rank': 1, 'rate': 0.05}, {'layer': 3, 'rank': 1, 'rate': 0.05}]
child['seed'] = 271
child['operator'] = 'l10-l3-pair'
child['prediction'] = 'Both target legs flip with the control intact.'
d['question'] = 'Does pairing the recurrent lead with an early attention site produce two wins?'
d['falsifier'] = 'Fewer flips or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l10-l3.json', 'w', encoding='utf-8'), indent=2)
print('ok')