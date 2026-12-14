import json

path = 'trials/evolution/plan-l27-s79.json'
d = json.load(open(path, encoding='utf-8'))
child = d['children'][0]
child['edits'] = [{'layer': 19, 'rank': 1, 'rate': 0.05}, {'layer': 23, 'rank': 1, 'rate': 0.05}]
child['seed'] = 89
child['operator'] = 'l19-l23-pair'
child['prediction'] = 'At least one target leg flips with the control intact.'
d['question'] = 'Do two middle attention sites at very low magnitude move legs on the fresh goal?'
d['falsifier'] = 'No flip or a lost control would close this pair.'
json.dump(d, open('trials/evolution/plan-l19-l23.json', 'w', encoding='utf-8'), indent=2)
print('ok')