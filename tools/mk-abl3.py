import json

d = json.load(open('trials/evolution/plan-l33-c.json', encoding='utf-8'))
d['question'] = 'Does the repeatable deep site interact with the earlier winner?'
d['falsifier'] = 'Identical verdict sets for A and B mean one carries nothing measurable.'
d['children'] = [
    {'name': 'A', 'edits': [{'layer': 33, 'rank': 1, 'rate': 0.05}], 'seed': 499,
     'hypothesis': 'The repeatable site flips exactly one leg again.',
     'operator': 'abl3-a-l33', 'prediction': 'One win with tie plus one both_failed pattern.'},
    {'name': 'B', 'edits': [{'layer': 13, 'rank': 1, 'rate': 0.05}], 'seed': 499,
     'hypothesis': 'The earlier winner flips a leg with this mixture.',
     'operator': 'abl3-b-l13', 'prediction': 'At least one target leg wins.'},
    {'name': 'AB', 'edits': [{'layer': 33, 'rank': 1, 'rate': 0.05}, {'layer': 13, 'rank': 1, 'rate': 0.05}],
     'seed': 499, 'hypothesis': 'Pairing cancels the reproducible flip.',
     'operator': 'abl3-ab', 'prediction': 'Both target legs fail while the control ties.'}]
json.dump(d, open('trials/evolution/plan-abl3.json', 'w', encoding='utf-8'), indent=2)
print('ok')