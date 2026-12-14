import json

d = json.load(open('trials/evolution/plan-l13-s293.json', encoding='utf-8'))
d['question'] = 'Does the survivor act alone, and does adding a late site change the outcome?'
d['falsifier'] = 'If A and B give identical verdict sets, only one site carries the effect.'
d['children'] = [
    {'name': 'A', 'edits': [{'layer': 13, 'rank': 1, 'rate': 0.05}], 'seed': 379,
     'hypothesis': 'The recurrent survivor alone repairs both target legs.',
     'operator': 'abl-a-l13', 'prediction': 'Two target legs flip with control intact.'},
    {'name': 'B', 'edits': [{'layer': 31, 'rank': 1, 'rate': 0.05}], 'seed': 379,
     'hypothesis': 'A late attention site is inert on this goal.',
     'operator': 'abl-b-l31', 'prediction': 'No leg flips and the control holds.'},
    {'name': 'AB', 'edits': [{'layer': 13, 'rank': 1, 'rate': 0.05}, {'layer': 31, 'rank': 1, 'rate': 0.05}],
     'seed': 379, 'hypothesis': 'Adding the late site dilutes or changes the survivor effect.',
     'operator': 'abl-ab', 'prediction': 'Both legs flip and the written value changes beyond wrapping.'}]
json.dump(d, open('trials/evolution/plan-abl-l13-l31.json', 'w', encoding='utf-8'), indent=2)
print('ok')