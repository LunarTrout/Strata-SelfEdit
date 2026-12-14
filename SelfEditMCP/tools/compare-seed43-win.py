import json, re

tid = '05479f32b3cb3c7037c1400b'
for leg in ('transition-a',):
    for kind in ('base', 'candidate'):
        d = json.load(open('trials/%s/%s.%s.json' % (tid, leg, kind), encoding='utf-8'))
        ans = (d.get('files') or {}).get('answer.json')
        cells = [int(x) for x in re.findall(r'-?\d+', str(ans))]
        print(leg, kind, '| cells:', len(cells), '| first20:', cells[:20])