import json

d = json.load(open('trials/evolution/plan-l27-l31.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 11, 'rank': 1, 'rate': 0.05}, {'layer': 27, 'rank': 1, 'rate': 0.05}]
child['seed'] = 113
child['operator'] = 'l11-l27-pair-fresh'
child['prediction'] = 'At least two target legs flip with the control intact.'
d['question'] = 'Do two sites with earlier win history move legs together on the fresh goal?'
d['falsifier'] = 'Fewer flips than either alone or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l11-l27.json', 'w', encoding='utf-8'), indent=2)
print('ok')