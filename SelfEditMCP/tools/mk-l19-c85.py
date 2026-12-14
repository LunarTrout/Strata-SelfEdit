import json

d = json.load(open('trials/evolution/plan-l13-c85.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 19, 'rank': 1, 'rate': 0.05}]
child['seed'] = 487
child['operator'] = 'qsa-l19-goal85'
child['prediction'] = 'One target leg wins with the retained control held.'
d['question'] = 'Does an attention site work where the recurrent one was flat?'
d['falsifier'] = 'No flip or a lost control closes this site on that goal.'
json.dump(d, open('trials/evolution/plan-l19-c85.json', 'w', encoding='utf-8'), indent=2)
print('ok')