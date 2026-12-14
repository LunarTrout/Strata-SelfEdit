import json, os

tid = 'd71eeaa1c96490e1190bdd32'
for leg in ('probe-1-r0', 'probe-1-r2', 'probe-1-r1'):
    base = os.path.join('trials', tid, leg + '.base.json')
    cand = os.path.join('trials', tid, leg + '.cand.json')
    if not os.path.exists(base):
        print(leg, 'missing base artifact')
        continue
    d = json.load(open(base, encoding='utf-8'))
    print(leg, '| finish:', d.get('finish'), '| keys:', sorted(d.keys())[:10])
    ans = (d.get('files') or {}).get('answer.json')
    print('   answer:', str(ans)[:90])
print('--- candidate artifacts present:')
for f in sorted(os.listdir(os.path.join('trials', tid))):
    print(' ', f)