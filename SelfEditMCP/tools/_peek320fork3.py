import json,pathlib,subprocess,sys,tempfile
F=pathlib.Path('trials/a41a2d30a4d820fc35fe14a7')
rows=[]
for p in sorted(F.glob('*.base.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    files=d.get('files') or {}
    harness=[k for k in files if k!='move.py']
    row={'leg':p.name.replace('.base.json',''),'steps':d['steps'],'finish':d['finish'],
         'tok':d['usage']['completion_tokens'],'reasoning':d['usage']['completion_tokens_details']['reasoning_tokens'],
         'harness':harness,'elapsed_s':d['elapsed_s']}
    with tempfile.TemporaryDirectory() as td:
        tdp=pathlib.Path(td)
        for k,v in files.items(): (tdp/k).write_text(v,encoding='utf-8')
        outs=[]
        for h in harness:
            r=subprocess.run([sys.executable,h],cwd=td,capture_output=True,text=True)
            src=files[h]
            outs.append({'file':h,'exit':r.returncode,'markers':[m for m in ('random','product','itertools','enumerate') if m in src],
                         'tail':(r.stdout+r.stderr).strip().splitlines()[-1][:140] if r.returncode else 'PASS'})
        row['runs']=outs
    rows.append(row)
    print(row['leg'],'steps',row['steps'],'finish',row['finish'],'tok',row['tok'],'reasoning',row['reasoning'])
    for o in row['runs']: print('    ',o['file'],'exit',o['exit'],o['markers'],'|',o['tail'])
pathlib.Path('trials/logic-fork/traj320_fork_a41a2d30.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
print('wrote trials/logic-fork/traj320_fork_a41a2d30.json')
