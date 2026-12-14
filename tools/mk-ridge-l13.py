import json

d = json.load(open('trials/evolution/plan-l13-s293.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 13, 'rank': 1, 'rate': 0.05, 'method': 'ridge'}]
child['seed'] = 389
child['operator'] = 'ridge-l13-alone'
child['prediction'] = 'Both target legs flip on the goal where the blend won twice.'
d['question'] = 'Does a protected fit at the winning site reproduce two wins?'
d['falsifier'] = 'Fewer flips or a lost control shows the fitted form is worse.'
json.dump(d, open('trials/evolution/plan-ridge-l13.json', 'w', encoding='utf-8'), indent=2)
print('ok')