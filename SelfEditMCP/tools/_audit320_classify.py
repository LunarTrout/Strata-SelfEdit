import json,pathlib,re,subprocess,sys,tempfile
TR=pathlib.Path('trials/54d10c9be7b75f051af0d0f3')
res=[]
for p in sorted(TR.glob('regression-*.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig')); mv=d['files']['move.py']
    leg=p.name.replace('regression-2048-move-ws.','').replace('.json','')
    vi=0
    for m in d['trajectory']['messages']:
        if m.get('role')!='assistant': continue
        c=m.get('content')
        if isinstance(c,list): c=' '.join(str(x.get('text','')) for x in c if isinstance(x,dict))
        try: obj=json.loads(c)
        except Exception: continue
        a=obj.get('args',{})
        if obj.get('tool')!='write_file' or a.get('path')!='check.py': continue
        vi+=1; src=a.get('content','')
        with tempfile.TemporaryDirectory() as td:
            tdp=pathlib.Path(td); (tdp/'move.py').write_text(mv,encoding='utf-8'); (tdp/'check.py').write_text(src,encoding='utf-8')
            r=subprocess.run([sys.executable,'check.py'],cwd=td,capture_output=True,text=True)
        err=r.stdout+r.stderr
        line=re.findall(r'line (\d+), in <module>',err)
        failing=None
        if r.returncode!=0 and line:
            n=int(line[-1]); lines=src.splitlines()
            failing=lines[n-1].strip()[:120] if n-1<len(lines) else ''
        cat='syntax' if 'SyntaxError' in err else ('pass' if r.returncode==0 else ('hand_gold' if failing and ('exp' in failing or 'cases' in failing or 'assert nb == exp' in failing or re.search(r'\[\[4|\[0, 0|assert sc ==',failing)) else ('differential' if failing and 'want' in failing else 'other')))
        res.append({'leg':leg,'version':vi,'exit':r.returncode,'category':cat,'failing_line':failing})
for r in res: print(r['leg'],r['version'],r['exit'],r['category'],'|',(r['failing_line'] or '')[:70])
pathlib.Path('trials/logic-fork/traj320_failure_classification.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf-8')
from collections import Counter
print(Counter((r['leg'],r['category']) for r in res))
