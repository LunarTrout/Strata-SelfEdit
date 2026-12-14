import json,pathlib
f=pathlib.Path('trials/54d10c9be7b75f051af0d0f3')
out=[]
for p in sorted(f.glob('regression-*.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    out.append('########## '+p.name)
    out.append('steps=%s finish=%s elapsed=%.1f wall=%s usage=%s'%(d['steps'],d['finish'],d['elapsed_s'],d['wall_detail'],json.dumps(d['usage'])))
    out.append('--- content ---')
    out.append(d['content'])
    out.append('--- events ---')
    for e in d['events']:
        s=json.dumps(e,ensure_ascii=False)
        out.append(s[:600])
    out.append('--- workspace_listing ---')
    out.append(json.dumps(d['workspace_listing'],ensure_ascii=False)[:1500])
    t=d['trajectory']
    out.append('--- trajectory: blobs=%d checkpoints=%d messages=%d'%(len(t['blobs']),len(t['checkpoints']),len(t['messages'])))
    for i,m in enumerate(t['messages'][:40]):
        c=m.get('content')
        if isinstance(c,list):
            c=' '.join(str(x.get('text',''))[:200] if isinstance(x,dict) else str(x)[:200] for x in c)
        out.append('[%d] %s: %s'%(i,m.get('role'),str(c)[:700].replace('\n',' | ')))
    out.append('--- files ---')
    for k,v in d['files'].items():
        out.append('## file %s (%d chars)'%(k,len(v)))
        out.append(v)
pathlib.Path('trials/logic-fork/traj320_dump.txt').write_text('\n'.join(out),encoding='utf-8')
print('wrote', len('\n'.join(out)), 'chars')
