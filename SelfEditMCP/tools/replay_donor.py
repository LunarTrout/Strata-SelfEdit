"""Run one recorded fit prefix as an isolated paired diagnostic, waiting only for its child."""
import sys,json,time,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import projection_tools as pt
from step_lab import D
def run(index,side,donor,other,layer):
    jobs=[json.loads(f.read_text()) for f in D.glob('*-*.json')]
    def find(i,s):
        j=next(j for j in jobs if j.get('index')==i and j['side']==s and j['split']=='fit')
        if j['leader']!=json.loads((ROOT/'leader.json').read_text()) or j['leader']['adapter_id']:
            raise ValueError('Require matching bare editor for this probe')
        return Path(j['result_path']).parent
    q=find(index,side)
    ids=list(map(int,(q.parent/'prompt.tokens').read_text().split(',')))
    ref=find(donor,other)/f'base.L{layer}.before.f32'
    if layer not in (19,23,27,31,35,39):raise ValueError('Use a captured QSA site')
    job=pt.start_projection_diagnostic('c3b76930ba8983be87fe46a0',ids,layer,len(ids)-2,'qsa_output',str(ref))
    print(job['run_id'],flush=True)
    deadline=time.monotonic()+180
    while not Path(job['result_path']).is_file():
        log=Path(job['log_path']).read_text(errors='replace')
        if time.monotonic()>deadline or 'Traceback' in log:raise RuntimeError(job['log_path'])
        time.sleep(.25)
    from step_probe_eval import main
    main(job['run_id'])
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),sys.argv[4],int(sys.argv[5]))
