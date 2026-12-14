import json

d = json.load(open('trials/evolution/plan-l13-xfer.json', encoding='utf-8'))
d['calibration'] = '448676aae7bbb4e757d472ef'
child = d['children'][0]
child['edits'] = [{'layer': 13, 'rank': 1, 'rate': 0.05}, {'layer': 27, 'rank': 1, 'rate': 0.05}]
child['seed'] = 311
child['operator'] = 'l13-l27-composite'
child['prediction'] = 'Both target legs flip on the goal where layer thirteen alone won twice.'
d['question'] = 'Does adding a late attention site to the surviving recurrent edit keep both wins?'
d['falsifier'] = 'Fewer flips or a lost control shows the pair dilutes the survivor.'
json.dump(d, open('trials/evolution/plan-l13-l27.json', 'w', encoding='utf-8'), indent=2)
print('ok')