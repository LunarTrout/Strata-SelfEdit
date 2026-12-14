import json,pathlib
s=json.loads(pathlib.Path('trials/logic-fork/siblings.json').read_text(encoding='utf-8-sig'))
print(type(s).__name__, (list(s.keys())[:8] if isinstance(s,dict) else len(s)))
txt=json.dumps(s)[:1200]; print(txt)
e=pathlib.Path('trials/logic-fork/sibling-errors.json')
if e.exists():
    d=json.loads(e.read_text(encoding='utf-8-sig'))
    print('errors type',type(d).__name__, (len(d) if isinstance(d,list) else list(d.keys())[:6]))
    print(json.dumps(d if isinstance(d,dict) else d[:2])[:900])
sub=json.loads(pathlib.Path('trials/2f416d92647512600f5627fc.json').read_text(encoding='utf-8-sig')) if pathlib.Path('trials/2f416d92647512600f5627fc.json').exists() else None
if sub:
    for g in sub['bundle']['groups']:
        for c in g['cases']:
            print('case',c['id'],'input keys',list((c.get('input') or {}).keys()))
            t=(c.get('input') or {}).get('task') or (c.get('input') or {}).get('prompt')
            print('  task:',str(t)[:500])
