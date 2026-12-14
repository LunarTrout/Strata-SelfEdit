import json,pathlib,re
F=pathlib.Path('trials/2f893357658de3bc538e81de')
man=json.loads(pathlib.Path('trials/manifests/traj323-label-bbeh7.json').read_text(encoding='utf-8-sig'))
targets={c['id']:str(c['oracle']['answer']) for g in man['groups'] for c in g['cases']}
for p in sorted(F.glob('*.base.json')):
    cid=p.name.split('.')[0]
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    txt=str(d.get('content') or '')
    tail=txt.strip().splitlines()[-1][:120] if txt.strip() else ''
    print(cid,'| target=',repr(targets.get(cid))[:40],'| tail=',repr(tail)[:120])
