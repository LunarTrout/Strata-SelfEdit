import json

d = json.load(open('trials/evolution/plan-l5-transfer.json', encoding='utf-8'))
d['calibration'] = '448676aae7bbb4e757d472ef'
child = d['children'][0]
child['edits'] = [{'layer': 6, 'rank': 1, 'rate': 0.05}]
child['seed'] = 227
child['operator'] = 'gdn-l6-single'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Does a neighbouring early recurrent site move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this site.'
json.dump(d, open('trials/evolution/plan-l6.json', 'w', encoding='utf-8'), indent=2)
print('ok')