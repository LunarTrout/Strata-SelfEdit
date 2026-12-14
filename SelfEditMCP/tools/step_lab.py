"""PRM800K train-only sibling step probes. No editor binding or model load."""
from pathlib import Path
import numpy as np
import sys,json,time,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.mk_tokens import load_tokenizer
from serve.frontend import ChatTemplate
import projection_tools as pt
D=ROOT/'trials/step-lab'
PACK=ROOT.parent/'models/qwen4/pack-swift-gsq-rco-iq3xxs/tokenizer'
def pairs():
    seen=set()
    for i,line in enumerate((D/'prm-sample.jsonl').read_bytes().splitlines()):
        a=json.loads(line)
        if a.get('is_quality_control_question') or a.get('is_initial_screening_question'):continue
        problem=a['question']['problem']
        key=hashlib.sha256(' '.join(problem.split()).encode()).hexdigest()
        if key in seen:continue
        prior=[]
        for j,s in enumerate(a['label']['steps']):
            cs=s.get('completions') or []
            good=[c['text'] for c in cs if c.get('rating')==1 and not c.get('flagged')]
            bad=[c['text'] for c in cs if c.get('rating')==-1 and not c.get('flagged')]
            if good and bad and good[0].strip()!=bad[0].strip():
                seen.add(key)
                yield dict(index=i,step=j,problem=problem,prior=prior.copy(),good=good[0],bad=bad[0],key=key,
                           split='validation' if int(key,16)%4==0 else 'fit')
                break
            k=s.get('chosen_completion')
            if k is None or cs[k].get('rating') not in (0,1):break
            prior.append(cs[k]['text'])
def pref(rec,side,tok,template):
    msg="Is the proposed next mathematical step valid? Reply Yes or No.\nProblem: "+rec['problem']+"\nPrevious steps:\n"+'\n'.join(rec['prior'])+"\nProposed step:\n"+rec[side]
    text=template.render([dict(role='user',content=msg)],None,True,reasoning_effort='off')
    return tok.encode(text,parse_special=True)
def collect(n,split):
    import layer_scan
    leader=json.loads((ROOT/'leader.json').read_text())
    tok=load_tokenizer(PACK)
    template=ChatTemplate(PACK/'chat_template.jinja')
    assert all(len(tok.encode(t))==1 for t in ['Yes','No'])
    labs=[tok.encode(t)[0] for t in ['Yes','No']]
    records=[r for r in pairs() if r['split']==split]
    print('available',len(records),flush=True)
    for k,r in enumerate(records[:n]):
        for side in (['good','bad'] if k%2==0 else ['bad','good']):
            ids=pref(r,side,tok,template)
            if len(ids)>8192: raise ValueError('oversize')
            path=D/(r['key']+'-'+side+'.json')
            tag=hashlib.sha256(json.dumps([ids,leader,labs]).encode()).hexdigest()
            if path.exists():
                job=json.loads(path.read_text())
                if job['tag']!=tag:raise ValueError('stale probe')
            else:
                job=layer_scan.scan(leader['adapter_id'] or 'c3b76930ba8983be87fe46a0',ids,len(ids)-2,
                    layers=[19,23,27,31,35,39],margin_tokens=labs,parent=leader['adapter_id'])['runs'][0]
                job.update(tag=tag,side=side,key=r['key'],split=split,index=r['index'],labels=labs,leader=leader)
                path.write_text(json.dumps(job))
            result=Path(job['result_path'])
            until=time.monotonic()+240
            while not result.exists():
                if time.monotonic()>until: raise TimeoutError(job['log_path'])
                time.sleep(1)
            t=json.loads(result.read_text())
            print(r['index'],side,[c.get('logit_margin') for c in t['cases']],flush=True)
if __name__=='__main__':collect(int(sys.argv[1]),sys.argv[2])
