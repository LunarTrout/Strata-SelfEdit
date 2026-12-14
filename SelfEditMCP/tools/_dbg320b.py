import json,pathlib,subprocess,sys,tempfile
d=json.loads(pathlib.Path('trials/07df8b7f065f5433fbc2d041/ctl-sham-note.base.json').read_text(encoding='utf-8-sig'))
mv=d['files']['move.py']
probe=("import json\nfrom move import move\n"
 "boards=[[[2,2,4,4],[0,2,0,2],[4,4,8,0],[2,0,2,0]],[[2,2,2,2],[0,0,0,0],[0,0,0,0],[0,0,0,0]],[[0,0,0,0],[0,0,0,0],[0,0,0,0],[0,0,0,0]]]\n"
 "out=[]\nfor b in boards:\n  for dd in ('left','right','up','down'):\n    out.append(move([r[:] for r in b],dd)[0])\nprint(json.dumps(out))\n")
with tempfile.TemporaryDirectory() as td:
    pathlib.Path(td,'move.py').write_text(mv,encoding='utf-8')
    r=subprocess.run([sys.executable,'-c',probe],cwd=td,capture_output=True,text=True)
    print('rc',r.returncode); print(r.stderr[-300:])
    if r.returncode==0: print(str(json.loads(r.stdout.strip().splitlines()[-1]))[:200])
