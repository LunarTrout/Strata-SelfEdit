import json

d = json.load(open('trials/evolution/plan-l17-l21.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 23, 'rank': 1, 'rate': 0.05, 'method': 'ridge'},
                  {'layer': 27, 'rank': 1, 'rate': 0.05, 'method': 'ridge'}]
child['seed'] = 149
child['operator'] = 'ridge-pair-fresh'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Do two protected fits together move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control closes this combination.'
json.dump(d, open('trials/evolution/plan-ridge-pair.json', 'w', encoding='utf-8'), indent=2)
print('ok')