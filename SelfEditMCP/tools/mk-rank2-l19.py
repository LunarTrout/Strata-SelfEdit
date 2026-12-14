import json

d = json.load(open('trials/evolution/plan-l23-rank2.json', encoding='utf-8'))
d['calibration'] = '448676aae7bbb4e757d472ef'
child = d['children'][0]
child['edits'] = [{'layer': 19, 'rank': 2, 'rate': 0.1}]
child['seed'] = 107
child['operator'] = 'l19-rank2-fresh'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Does a two direction mid attention edit move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this shape there.'
json.dump(d, open('trials/evolution/plan-l19-rank2.json', 'w', encoding='utf-8'), indent=2)
print('ok')