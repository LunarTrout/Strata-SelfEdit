import json,pathlib
best=None
for p in sorted(pathlib.Path('trials/manifests').glob('*.json')):
    try: d=json.loads(p.read_text(encoding='utf-8-sig'))
    except Exception: continue
    ids=[c.get('id') for g in d.get('groups',[]) for c in g.get('cases',[])]
    if 'word_sorting-0' in ids and 'retained' not in ids:
        best=(p,ids); break
print(best[0].name if best else None, best[1] if best else None)
if best:
    d=json.loads(best[0].read_text(encoding='utf-8-sig'))
    print('budget',d.get('budget'),'max_tokens',d.get('max_tokens'),'effort',d.get('reasoning_effort'),'promotion',d.get('promotion'))
    for g in d['groups']:
        for c in g['cases']:
            print(' ',c['id'],'step_tokens',(c.get('input') or {}).get('step_tokens'),'max_steps',(c.get('input') or {}).get('max_steps'),'resume',len((c.get('input') or {}).get('resume_messages') or []),'graders',[x['id'] for x in c.get('graders',[])])
