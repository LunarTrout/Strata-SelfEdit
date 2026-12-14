import json,pathlib,collections
s=json.loads(pathlib.Path('trials/logic-fork/siblings.json').read_text(encoding='utf-8-sig'))
seen=collections.defaultdict(list)
for c in s['contrasts']:
    y=(c.get('yes') or [None])[0]
    task=((y or {}).get('source') or {}).get('id')
    if task!='0ca9ddb6': continue
    for side in ('yes','no'):
        for x in (c.get(side) or []):
            sha=(x.get('input_sha') or '')[:12]
            if sha: seen[(side,sha)].append(x['id'])
uniq={k:sorted(set(v)) for k,v in seen.items()}
pos=[k for k in uniq if k[0]=='yes']; neg=[k for k in uniq if k[0]=='no']
print('distinct inputs: pass',len(pos),'fail',len(neg))
shared=set(pos)&set(neg)
print('same input in both outcomes (unstable):',len(shared))
out={'pass_inputs':pos[:6],'fail_inputs':neg[:6]}
pathlib.Path('trials/logic-fork/arc_inputs.json').write_text(json.dumps(out,indent=1),encoding='utf-8')
print(json.dumps(out)[:600])
