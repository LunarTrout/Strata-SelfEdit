import json

d = json.load(open('trials/evolution/plan-l19-l23.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 12, 'rank': 1, 'rate': 0.05}, {'layer': 24, 'rank': 1, 'rate': 0.05}]
child['seed'] = 97
child['operator'] = 'l12-l24-pair'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Do two recurrent sites at very low magnitude move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l12-l24.json', 'w', encoding='utf-8'), indent=2)
print('ok')