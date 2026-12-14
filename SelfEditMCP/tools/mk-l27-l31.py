import json

d = json.load(open('trials/evolution/plan-l19-rank2.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 27, 'rank': 1, 'rate': 0.05}, {'layer': 31, 'rank': 1, 'rate': 0.05}]
child['seed'] = 109
child['operator'] = 'l27-l31-pair-fresh'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Do two late attention sites together move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this pair there.'
json.dump(d, open('trials/evolution/plan-l27-l31.json', 'w', encoding='utf-8'), indent=2)
print('ok')