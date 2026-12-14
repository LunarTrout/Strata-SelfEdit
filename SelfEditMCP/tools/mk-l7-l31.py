import json

d = json.load(open('trials/evolution/plan-l19-l23.json', encoding='utf-8'))
d['calibration'] = 'a73280d6505cb70a97f11f69'
child = d['children'][0]
child['edits'] = [{'layer': 7, 'rank': 1, "rate": 0.05}, {'layer': 31, 'rank': 1, 'rate': 0.05}]
child['seed'] = 101
child['operator'] = 'l7-l31-pair'
child['prediction'] = 'At least one target leg flips with the retained control intact.'
d['question'] = 'Do early and late attention sites together move a leg on the workspace goal?'
d['falsifier'] = 'No flip or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l7-l31.json', 'w', encoding='utf-8'), indent=2)
print('ok')