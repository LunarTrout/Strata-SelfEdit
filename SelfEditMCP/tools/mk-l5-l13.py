import json

d = json.load(open('trials/evolution/plan-l5-r10.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 5, 'rank': 1, 'rate': 0.05}, {'layer': 13, 'rank': 1, 'rate': 0.05}]
child['seed'] = 223
child['operator'] = 'l5-l13-pair-fresh'
child['prediction'] = 'Both target legs flip with the control intact.'
d['question'] = 'Do two recurrent sites that each gave partial wins together produce two wins?'
d['falsifier'] = 'Fewer flips or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l5-l13.json', 'w', encoding='utf-8'), indent=2)
print('ok')