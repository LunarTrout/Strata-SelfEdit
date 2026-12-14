import sys,time,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab import *
import layer_scan
from urllib.request import Request,urlopen
leader,s,_=e.live()
logfile=ROOT.parent/'logs/selfedit/lease-swift-l23-8083/engine.log'
messages=[]
def ask(text,trial=False):
    turns=[] if trial else messages
    turns.append(dict(role="user",content=text))
    data=dict(model=s.TRIAL_MODEL,messages=turns,max_tokens=8,temperature=0)
    headers={'Content-Type':'application/json','X-Strata-Adapter':'off'}
    if trial:headers['X-Strata-SelfEdit-Trial']='1'
    with urlopen(Request(s.TRIAL_SERVER+'/v1/chat/completions',data=json.dumps(data).encode(),headers=headers),timeout=120) as f:
        result=json.load(f);print(result['usage'],flush=True)
        turns.append(dict(role='assistant',content='OK'))
long='Cache retention test. Read this sequence. '+'Inspect the next data block. '*900
if '--resume' in sys.argv:
    for m in [long+'First.','Second.','Third.']:
        messages.extend([dict(role='user',content=m),dict(role='assistant',content='OK')])
    ask('Fourth.')
    sys.exit(0)
ask(long+'First.')
job=layer_scan.scan('032c1194f04bd8133ef6f31c',list(range(100,2148)),500,[1,23])['runs'][0]
print(job['log_path'],flush=True)
for _ in range(90):
    if Path(job['result_path']).exists():break
    if 'Traceback' in Path(job['log_path']).read_text(errors='replace'):raise RuntimeError(job['log_path'])
    time.sleep(1)
print(g.load(Path(job['result_path']))['circuit']['arms'])
ask('Second.')
ask('Reply with OK.',True)
ask('Third.')
print([l for l in logfile.read_text(errors='replace').splitlines()[-120:] if 'reused +' in l][-7:])

