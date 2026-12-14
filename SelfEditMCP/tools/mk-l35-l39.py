import json

d = json.load(open('trials/evolution/plan-l27-l35.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 35, 'rank': 1, 'rate': 0.05}, {'layer': 39, 'rank': 1, 'rate': 0.05}]
child['seed'] = 137
child['operator'] = 'l35-l39-pair-fresh'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Do two very late attention sites move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l35-l39.json', 'w', encoding='utf-8'), indent=2)
print('ok')