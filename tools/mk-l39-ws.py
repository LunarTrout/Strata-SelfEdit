import json

d = json.load(open('trials/evolution/plan-l29.json', encoding='utf-8'))
d['calibration'] = 'a73280d6505cb70a97f11f69'
child = d['children'][0]
child['edits'] = [{'layer': 39, 'rank': 1, 'rate': 0.05}]
child['seed'] = 163
child['operator'] = 'qsa-l39-workspace'
child['prediction'] = 'At least one target leg flips with the retained control intact.'
d['question'] = 'Does the last attention layer at low magnitude move a leg on the workspace goal?'
d['falsifier'] = 'No flip or a lost control closes this site there.'
json.dump(d, open('trials/evolution/plan-l39-ws.json', 'w', encoding='utf-8'), indent=2)
print('ok')