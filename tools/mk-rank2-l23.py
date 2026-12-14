import json

d = json.load(open('trials/evolution/plan-l19-l23.json', encoding='utf-8'))
d['calibration'] = 'a73280d6505cb70a97f11f69'
child = d['children'][0]
child['edits'] = [{'layer': 23, 'rank': 2, 'rate': 0.1}]
child['seed'] = 103
child['operator'] = 'l23-rank2'
child['prediction'] = 'At least one target leg flips with the retained control intact.'
d['question'] = 'Does a two direction edit at layer twenty three move a leg on the workspace goal?'
d['falsifier'] = 'No flip or a lost control closes this shape.'
json.dump(d, open('trials/evolution/plan-l23-rank2.json', 'w', encoding='utf-8'), indent=2)
print('ok')