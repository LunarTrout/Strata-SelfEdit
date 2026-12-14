import json,pathlib
g=[x for x in json.loads(pathlib.Path('trials/logic-fork/contrast_groups.json').read_text(encoding='utf-8')) if x['key']=='76c6a7d14042'][0]
out={'task':g['task'],'pass':[],'fail':[]}
for side in ('pass','fail'):
    for tid in g[side][:3]:
        sub=pathlib.Path('trials')/(tid+'.json')
        if not sub.is_file(): print('missing submission',tid); continue
        d=json.loads(sub.read_text(encoding='utf-8-sig'))
        for gr in d['bundle']['groups']:
            for c in gr['cases']:
                inp=c.get('input') or {}
                tj=(inp.get('files') or {}).get('task.json') or ''
                msgs=inp.get('resume_messages') or []
                txt=' '.join(str(m.get('content'))[:400] for m in msgs)
                out[side].append({'trial':tid,'task_chars':len(tj),'prompt_chars':len(txt)})
                p=pathlib.Path('trials/logic-fork/sib_%s_%s.txt'%(side,tid[:8]))
                p.write_text((txt+'\n'+tj),encoding='utf-8')
        break
print(json.dumps(out,indent=1)[:1200])
