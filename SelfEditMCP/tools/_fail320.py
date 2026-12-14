import json,pathlib,subprocess,sys,tempfile
REF=pathlib.Path('tools/arbiter320.py').read_text(encoding='utf-8').split("REFERENCE = '''")[1].split("'''")[0]
F=pathlib.Path('trials/aa28e3d985a3c25bc2b5cb80')
for p in sorted(F.glob('*.json')):
    if p.name in ('result.json','state.json','pairs.partial.json'): continue
    d=json.loads(p.read_text(encoding='utf-8-sig')); files=d.get('files') or {}
    h=[k for k in files if k!='move.py']
    with tempfile.TemporaryDirectory() as td:
        tdp=pathlib.Path(td); (tdp/'move.py').write_text(REF,encoding='utf-8')
        for x in h: (tdp/x).write_text(files[x],encoding='utf-8')
        for x in h:
            r=subprocess.run([sys.executable,x],cwd=td,capture_output=True,text=True)
            tail=(r.stdout+r.stderr).strip().splitlines()[-1][:150] if r.returncode else 'PASS'
            print(p.name,'|',x,'exit',r.returncode,'|',tail)
