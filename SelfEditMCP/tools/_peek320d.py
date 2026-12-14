import json,pathlib,subprocess,sys,tempfile
F=pathlib.Path('trials/1b538e5f923e6ef1ec491bf2')
rows=[]
for p in sorted(list(F.glob('*.base.json'))+list(F.glob('*.candidate.json'))):
    d=json.loads(p.read_text(encoding='utf-8-sig')); files=d.get('files') or {}
    h=[k for k in files if k!='move.py']
    outs=[]
    with tempfile.TemporaryDirectory() as td:
        tdp=pathlib.Path(td)
        for k,v in files.items(): (tdp/k).write_text(v,encoding='utf-8')
        for x in h:
            r=subprocess.run([sys.executable,x],cwd=td,capture_output=True,text=True)
            outs.append((x,r.returncode,(r.stdout+r.stderr).strip().splitlines()[-1][:110] if r.returncode else 'PASS'))
    rows.append({'leg':p.name,'steps':d['steps'],'finish':d['finish'],'tok':d['usage']['completion_tokens'],
                 'reasoning':d['usage']['completion_tokens_details']['reasoning_tokens'],'runs':outs})
    print(rows[-1]['leg'],'steps',rows[-1]['steps'],'finish',rows[-1]['finish'],'tok',rows[-1]['tok'],'reason',rows[-1]['reasoning'])
    for o in outs: print('     ',o)
tot=sum(r['tok'] for r in rows)
print('sum leg tokens:',tot)
pathlib.Path('trials/logic-fork/traj320_legs_1b538e5f.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
