import json, re

tid = '6d33da2b4fed1d81c3ad7143'
for leg in ('transition-a', 'transition-b'):
    a = json.load(open('trials/%s/%s.base.json' % (tid, leg), encoding='utf-8'))
    b = json.load(open('trials/%s/%s.candidate.json' % (tid, leg), encoding='utf-8'))
    ca = [int(x) for x in re.findall(r'-?\d+', str(a['files']['answer.json']))]
    cb = [int(x) for x in re.findall(r'-?\d+', str(b['files']['answer.json']))]
    diff = [i for i, (x, y) in enumerate(zip(ca, cb)) if x != y]
    print(leg, len(ca), len(cb), 'identical' if ca == cb else 'diff at ' + str(diff[:10]))
