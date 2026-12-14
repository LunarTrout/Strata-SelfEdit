import json

d = json.load(open('trials/evolution/plan-l13-s293.json', encoding='utf-8'))
d['calibration'] = 'a73280d6505cb70a97f11f69'
child = d['children'][0]
child['seed'] = 307
child['operator'] = 'gdn-l13-transfer-survivor'
child['prediction'] = 'Both target legs flip on a goal this site never saw.'
d['question'] = 'Does the surviving recurrent edit transfer to another goal?'
d['falsifier'] = 'Fewer flips or a lost control shows the win is goal bound.'
json.dump(d, open('trials/evolution/plan-l13-xfer.json', 'w', encoding='utf-8'), indent=2)
print('ok')