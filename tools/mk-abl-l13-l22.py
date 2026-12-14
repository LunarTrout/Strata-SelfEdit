import json

d = json.load(open('trials/evolution/plan-l22.json', encoding='utf-8'))
d['question'] = 'Does the inert site change what the winning site does?'
d['falsifier'] = 'Identical verdict sets for A and B mean one site carries nothing measurable.'
d['children'] = [
    {'name': 'A', 'edits': [{'layer': 13, 'rank': 1, 'rate': 0.05}], 'seed': 457,
     'hypothesis': 'The recurrent survivor flips a target leg on this goal.',
     'operator': 'abl2-a-l13', 'prediction': 'One target leg wins with the control held.'},
    {'name': 'B', 'edits': [{'layer': 22, 'rank': 1, 'rate': 0.05}], 'seed': 457,
     'hypothesis': 'The layer twenty two edit leaves verdicts untouched.',
     'operator': 'abl2-b-l22', 'prediction': 'Both target legs fail while the control ties.'},
    {'name': 'AB', 'edits': [{'layer': 13, 'rank': 1, 'rate': 0.05}, {'layer': 22, 'rank': 1, 'rate': 0.05}],
     'seed': 457, 'hypothesis': 'Combining them removes the survivor effect.',
     'operator': 'abl2-ab', 'prediction': 'The written value stays identical to the parent beyond wrapping.'}]
json.dump(d, open('trials/evolution/plan-abl2.json', 'w', encoding='utf-8'), indent=2)
print('ok')