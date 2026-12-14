import json

d = json.load(open('trials/evolution/plan-l5-r10.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 5, 'rank': 2, 'rate': 0.05}]
child['seed'] = 193
child['operator'] = 'gdn-l5-rank2'
child['prediction'] = 'Both target legs flip with the control intact.'
d['question'] = 'Does a two direction edit at the promising recurrent site reproduce two wins?'
d['falsifier'] = 'Fewer flips or a lost control closes this shape.'
json.dump(d, open('trials/evolution/plan-l5-rank2.json', 'w', encoding='utf-8'), indent=2)
print('ok')