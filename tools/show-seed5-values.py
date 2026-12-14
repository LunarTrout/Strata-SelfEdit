import json

tid = 'f4c27f6b3a8e8f0aa2428ed1'
for leg in ('probe-1-r0',):
    for kind in ('base', 'candidate'):
        d = json.load(open('trials/%s/%s.%s.json' % (tid, leg, kind), encoding='utf-8'))
        print(leg, kind, str((d.get('files') or {}).get('answer.json'))[:90])