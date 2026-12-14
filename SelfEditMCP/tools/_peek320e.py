import json,pathlib,subprocess,sys,tempfile
F=pathlib.Path('trials/2c0d604a82adb9d151c5d099')
rows=[]
for p in sorted(list(F.glob('*.base.json'))+list(F.glob('*.candidate.json'))):
    d=json.loads(p.read_text(encoding='utf-8-sig')); files=d.get('files') or {}
    h=[k for k in files if k!='move.py']; outs=[]
    with tempfile.TemporaryDirectory() as td:
        tdp=pathlib.Path(td)
        for k,v in files.items(): (tdp/k).write_text(v,encoding='utf-8')
        for x in h:
            r=subprocess.run([sys.executable,x],cwd=td,capture_output=True,text=True)
            outs.append((x,r.returncode,(r.stdout+r.stderr).strip().splitlines()[-1][:100] if r.returncode else 'PASS'))
    rows.append({'leg':p.name,'steps':d['steps'],'finish':d['finish'],'tok':d['usage']['completion_tokens'],
                 'reasoning':d['usage']['completion_tokens_details']['reasoning_tokens'],'runs':outs})
    print(rows[-1]['leg'],rows[-1]['steps'],rows[-1]['finish'],rows[-1]['tok'],rows[-1]['reasoning'])
    for o in outs: print('     ',o)
pathlib.Path('trials/logic-fork/traj320_legs_2c0d604a.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
