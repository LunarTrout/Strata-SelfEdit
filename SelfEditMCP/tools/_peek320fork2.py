import json,pathlib,re,subprocess,sys,tempfile
F=pathlib.Path('trials/07df8b7f065f5433fbc2d041')
for p in sorted(F.glob('*.base.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    files=d.get('files') or {}
    harness=[k for k in files if k!='move.py']
    print('#####',p.name,'steps',d['steps'],'finish',d['finish'],'tok',d['usage']['completion_tokens'],'reasoning',d['usage']['completion_tokens_details']['reasoning_tokens'],'harness',harness)
    print('content:',' | '.join(str(d.get('content')).splitlines()[:6])[:400])
    with tempfile.TemporaryDirectory() as td:
        tdp=pathlib.Path(td)
        for k,v in files.items(): (tdp/k).write_text(v,encoding='utf-8')
        for h in harness:
            r=subprocess.run([sys.executable,h],cwd=td,capture_output=True,text=True)
            src=files[h]
            print('   run',h,'exit',r.returncode,'| independent-markers:',[m for m in ('random','product','itertools','enumerate','range(4)') if m in src])
            if r.returncode: print('     ',(r.stdout+r.stderr).strip().splitlines()[-1][:160])
