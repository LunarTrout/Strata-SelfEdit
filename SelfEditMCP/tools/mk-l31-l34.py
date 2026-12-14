import json

d = json.load(open('trials/evolution/plan-ridge-pair.json', encoding='utf-8'))
d['calibration'] = 'a73280d6505cb70a97f11f69'
child = d['children'][0]
child['edits'] = [{'layer': 31, 'rank': 1, 'rate': 0.05}, {'layer': 34, 'rank': 1, 'rate': 0.05}]
child['seed'] = 151
child['operator'] = 'l31-l34-pair-workspace'
child['prediction'] = 'At least one target leg flips with the retained control intact.'
d['question'] = 'Do late attention and recurrent sites together move a leg on the workspace goal?'
d['falsifier'] = 'No flip or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l31-l34.json', 'w', encoding='utf-8'), indent=2)
print('ok')