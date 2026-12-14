import json

d = json.load(open('trials/evolution/plan-l11-l27.json', encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 27, 'rank': 1, 'rate': 0.05}, {'layer': 35, 'rank': 1, 'rate': 0.05}]
child['seed'] = 127
child['operator'] = 'l27-l35-pair-fresh'
child['prediction'] = 'At least two target legs flip with the control intact.'
d['question'] = 'Does pairing a site with win history against an untouched late layer move legs?'
d['falsifier'] = 'No flip or a lost control closes this pair.'
json.dump(d, open('trials/evolution/plan-l27-l35.json', 'w', encoding='utf-8'), indent=2)
print('ok')