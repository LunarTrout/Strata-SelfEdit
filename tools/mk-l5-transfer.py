import json

d = json.load(open('trials/evolution/plan-l5-r10.json', encoding='utf-8'))
d['calibration'] = 'a73280d6505cb70a97f11f69'
child = d['children'][0]
child['edits'] = [{'layer': 5, 'rank': 1, 'rate': 0.05}]
child['seed'] = 211
child['operator'] = 'gdn-l5-transfer'
child['prediction'] = 'At least one target leg flips with the retained control intact.'
d['question'] = 'Does the promising recurrent shape move a leg on a different goal?'
d['falsifier'] = 'No flip or a lost control closes it there.'
json.dump(d, open('trials/evolution/plan-l5-transfer.json', 'w', encoding='utf-8'), indent=2)
print('ok')