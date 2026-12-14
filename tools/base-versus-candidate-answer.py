import json, os

tid = 'd71eeaa1c96490e1190bdd32'
for leg in ('probe-1-r0', 'probe-1-r1', 'probe-1-r2'):
    for kind in ('base', 'candidate'):
        p = os.path.join('trials', tid, leg + '.' + kind + '.json')
        if not os.path.exists(p):
            print(leg, kind, 'missing')
            continue
        d = json.load(open(p, encoding='utf-8'))
        files = d.get('files') or {}
        ans = files.get('answer.json')
        print(leg, kind, '| finish:', d.get('finish'), '| answer:', str(ans)[:70],
              '| reasoning:', ((d.get('usage') or {}).get('completion_tokens')))
    print('---')