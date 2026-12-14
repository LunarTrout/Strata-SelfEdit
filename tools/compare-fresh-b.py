import json

tid = 'bcfda3472ab912b29015a742'
for leg in ('transition-a', 'transition-b'):
    for kind in ('base', 'candidate'):
        d = json.load(open('trials/%s/%s.%s.json' % (tid, leg, kind), encoding='utf-8'))
        files = d.get('files') or {}
        ans = files.get('answer.json')
        print(leg, kind, '| finish:', d.get('finish'), '| answer:', str(ans)[:80])
    print('---')