import json

d = json.load(open('trials/evolution/plan-l37-b.json', encoding='utf-8'))
d['question'] = 'Does the surviving deep site interact with the last attention layer?'
d['falsifier'] = 'Identical verdict sets for A and B mean one carries nothing measurable.'
d['children'] = [
    {'name': 'A', 'edits': [{'layer': 37, 'rank': 1, 'rate': 0.05}], 'seed': 581,
     'hypothesis': 'The survivor flips two legs again on this mixture.',
     'operator': 'abl4-a-l37', 'prediction': 'Both target legs win while the control ties.'},
    {'name': 'B', 'edits': [{'layer': 39, 'rank': 1, 'rate': 0.05}], 'seed': 581,
     'hypothesis': 'The last attention layer flips only one leg here.',
     'operator': 'abl4-b-l39', 'prediction': 'One target leg wins with one failing.'},
    {'name': 'AB', 'edits': [{'layer': 37, 'rank': 1, 'rate': 0.05}, {'layer': 39, 'rank': 1, 'rate': 0.05}],
     'seed': 581, 'hypothesis': 'Pairing them loses the control or both legs.',
     'operator': 'abl4-ab', 'prediction': 'A leg is lost compared to the parent.'}]
json.dump(d, open('trials/evolution/plan-abl4.json', 'w', encoding='utf-8'), indent=2)
print('ok')