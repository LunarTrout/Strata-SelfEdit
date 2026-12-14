import json

d = json.load(open('trials/evolution/plan-l10.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 10, 'rank': 1, 'rate': 0.05}, {'layer': 5, 'rank': 1, 'rate': 0.05}]
child['seed'] = 269
child['operator'] = 'l10-l5-composite'
child['prediction'] = 'Both target legs flip with the control intact.'
d['question'] = 'Do the two early leads together produce two wins on this goal?'
d['falsifier'] = 'Fewer flips or a lost control closes the composite.'
json.dump(d, open('trials/evolution/plan-l10-l5.json', 'w', encoding='utf-8'), indent=2)
print('ok')