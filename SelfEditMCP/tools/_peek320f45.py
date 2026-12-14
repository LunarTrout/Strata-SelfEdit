import json,pathlib,subprocess,sys,tempfile
F=pathlib.Path('trials/88f390f0c81e344bec5891f8')
rows=[]
for p in sorted(F.glob('*.json')):
    if p.name in ('result.json','state.json','pairs.partial.json'): continue
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    files=d.get('files') or {}
    harness=[k for k in files if k!='move.py']
    row={'file':p.name,'steps':d['steps'],'finish':d['finish'],'tok':d['usage']['completion_tokens'],
         'reasoning':d['usage']['completion_tokens_details']['reasoning_tokens'],'elapsed_s':d['elapsed_s'],'harness':harness}
    with tempfile.TemporaryDirectory() as td:
        tdp=pathlib.Path(td)
        for k,v in files.items(): (tdp/k).write_text(v,encoding='utf-8')
        runs=[]
        for h in harness:
            r=subprocess.run([sys.executable,h],cwd=td,capture_output=True,text=True)
            src=files[h]
            runs.append({'file':h,'exit':r.returncode,'markers':[m for m in ('random','product','itertools','enumerate') if m in src],
                         'tail':(r.stdout+r.stderr).strip().splitlines()[-1][:150] if r.returncode else 'PASS'})
        row['runs']=runs
    rows.append(row)
    print(row['file'],'steps',row['steps'],'finish',row['finish'],'tok',row['tok'],'reasoning',row['reasoning'])
    print('   content:',' | '.join(str(d.get('content')).splitlines()[:4])[:260])
    for o in row['runs']: print('   ',o['file'],'exit',o['exit'],o['markers'],'|',o['tail'])
pathlib.Path('trials/logic-fork/traj320_fork_88f390f0.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
print('wrote trials/logic-fork/traj320_fork_88f390f0.json')
