import json

d = json.load(open('trials/evolution/plan-l35-l39.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 17, 'rank': 1, 'rate': 0.05}, {'layer': 21, 'rank': 1, 'rate': 0.05}]
child['seed'] = 139
child['operator'] = 'l17-l21-pair-fresh'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Do two middle recurrent sites move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l17-l21.json', 'w', encoding='utf-8'), indent=2)
print('ok')